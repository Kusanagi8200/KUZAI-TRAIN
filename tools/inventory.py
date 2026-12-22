"""Bounded, read-only host inventory. No model or ML library is imported."""

import csv
import importlib.metadata
import importlib.util
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

MIB = 1024 ** 2
GIB = 1024 ** 3
MAX = {
    "CPU_LOGICAL": 4096, "CPU_PHYSICAL": 4096, "CPU_I9_13900H_PRESENT": 1,
    "RAM_TOTAL_MIB": 10**8, "RAM_AVAILABLE_MIB": 10**8,
    "DISK_TOTAL_GIB": 10**9, "DISK_FREE_GIB": 10**9,
    "GPU_COUNT": 256, "GPU_RTX_5060_COUNT": 256,
    "GPU_VRAM_TOTAL_MIB": 10**8, "GPU_VRAM_FREE_MIB": 10**8,
    "DRIVER_MAJOR": 9999, "DRIVER_MINOR": 9999, "DRIVER_PATCH": 9999,
    "OS_UBUNTU": 1, "OS_MAJOR": 999, "OS_MINOR": 999,
    "KERNEL_MAJOR": 999, "KERNEL_MINOR": 999, "KERNEL_PATCH": 9999,
    "PYTHON_MAJOR": 999, "PYTHON_MINOR": 999, "PYTHON_PATCH": 9999,
    "GIT_MAJOR": 999, "GIT_MINOR": 999, "GIT_PATCH": 9999,
    "PYTHON_VENV_AVAILABLE": 1, "NVCC_ON_PATH": 1,
    "NVCC_MAJOR": 999, "NVCC_MINOR": 999, "NVCC_PATCH": 9999,
    "TORCH_DISTRIBUTION_PRESENT": 1, "TORCH_MAJOR": 999,
    "TORCH_MINOR": 999, "TORCH_PATCH": 9999,
}


def require(condition):
    if not condition:
        raise ValueError("Invalid bounded inventory")


def version(text):
    match = re.match(r"^(\d+)\.(\d+)(?:\.(\d+))?", text)
    require(match is not None)
    return tuple(int(value or 0) for value in match.groups())


def version_fields(prefix, parts):
    return dict(zip((prefix + "_MAJOR", prefix + "_MINOR", prefix + "_PATCH"), parts))


def cpu_fields(text, logical):
    physical = set()
    i9 = 0
    for paragraph in text.split("\n\n"):
        fields = dict(line.split(":", 1) for line in paragraph.splitlines() if ":" in line)
        fields = {k.strip(): v.strip() for k, v in fields.items()}
        if "physical id" in fields and "core id" in fields:
            physical.add((fields["physical id"], fields["core id"]))
        if re.search(r"\bi9-13900H\b", fields.get("model name", ""), re.I):
            i9 = 1
    return {"CPU_LOGICAL": logical, "CPU_PHYSICAL": len(physical), "CPU_I9_13900H_PRESENT": i9}


def memory_fields(text):
    values = {}
    for line in text.splitlines():
        match = re.fullmatch(r"(MemTotal|MemAvailable):\s+(\d+)\s+kB", line)
        if match:
            values[match.group(1)] = int(match.group(2)) // 1024
    require(set(values) == {"MemTotal", "MemAvailable"})
    return {"RAM_TOTAL_MIB": values["MemTotal"], "RAM_AVAILABLE_MIB": values["MemAvailable"]}


def gpu_fields(text):
    rows = list(csv.reader(text.splitlines(), skipinitialspace=True))
    require(bool(rows) and all(len(row) == 4 for row in rows))
    totals, free, drivers = [], [], set()
    rtx = 0
    for name, total, available, driver in rows:
        require(total.strip().isdigit() and available.strip().isdigit())
        t, f = int(total), int(available)
        require(t > 0 and 0 <= f <= t)
        totals.append(t)
        free.append(f)
        drivers.add(version(driver.strip()))
        if re.fullmatch(r"(?:NVIDIA )?(?:GeForce )?RTX 5060", name.strip(), re.I):
            rtx += 1
    require(len(drivers) == 1)
    return {"GPU_COUNT": len(rows), "GPU_RTX_5060_COUNT": rtx,
            "GPU_VRAM_TOTAL_MIB": sum(totals), "GPU_VRAM_FREE_MIB": sum(free),
            **version_fields("DRIVER", drivers.pop())}


def os_fields(text, kernel):
    fields = dict(line.split("=", 1) for line in text.splitlines() if "=" in line)
    os_version = version(fields.get("VERSION_ID", "").strip('"\''))
    return {"OS_UBUNTU": int(fields.get("ID", "").strip('"\'') == "ubuntu"),
            "OS_MAJOR": os_version[0], "OS_MINOR": os_version[1],
            **version_fields("KERNEL", version(kernel))}


def validate(metrics):
    require(isinstance(metrics, dict) and set(metrics) == set(MAX))
    require(all(type(value) is int and 0 <= value <= MAX[key] for key, value in metrics.items()))
    m = metrics
    require(0 < m["CPU_LOGICAL"] and m["CPU_PHYSICAL"] <= m["CPU_LOGICAL"])
    require(0 < m["RAM_TOTAL_MIB"] and m["RAM_AVAILABLE_MIB"] <= m["RAM_TOTAL_MIB"])
    require(0 < m["DISK_TOTAL_GIB"] and m["DISK_FREE_GIB"] <= m["DISK_TOTAL_GIB"])
    require(0 < m["GPU_COUNT"] and m["GPU_RTX_5060_COUNT"] <= m["GPU_COUNT"])
    require(0 < m["GPU_VRAM_TOTAL_MIB"] and m["GPU_VRAM_FREE_MIB"] <= m["GPU_VRAM_TOTAL_MIB"])
    require(all(m[name] > 0 for name in ("DRIVER_MAJOR", "OS_MAJOR", "KERNEL_MAJOR", "PYTHON_MAJOR", "GIT_MAJOR")))
    for present, prefix in (("NVCC_ON_PATH", "NVCC"), ("TORCH_DISTRIBUTION_PRESENT", "TORCH")):
        if m[present] == 0:
            require(all(m[prefix + suffix] == 0 for suffix in ("_MAJOR", "_MINOR", "_PATCH")))
        else:
            require(m[prefix + "_MAJOR"] > 0)
    return dict(metrics)


def command(*args):
    result = subprocess.run(args, capture_output=True, text=True, timeout=15, check=False)
    require(result.returncode == 0)
    return result.stdout.strip()


def collect(root):
    # Read only procfs, OS metadata, filesystem capacity and version/query outputs.
    # No model loading, CUDA allocation, benchmark, package installation or service call.
    logical = os.cpu_count()
    require(type(logical) is int and logical > 0)
    disk = shutil.disk_usage(root)
    metrics = {**cpu_fields(Path("/proc/cpuinfo").read_text(), logical),
               **memory_fields(Path("/proc/meminfo").read_text()),
               "DISK_TOTAL_GIB": disk.total // GIB, "DISK_FREE_GIB": disk.free // GIB,
               **os_fields(Path("/etc/os-release").read_text(), os.uname().release),
               **version_fields("PYTHON", sys.version_info[:3]),
               "PYTHON_VENV_AVAILABLE": int(importlib.util.find_spec("venv") is not None)}
    git_version = command("git", "--version")
    require(git_version.startswith("git version "))
    metrics.update(version_fields("GIT", version(git_version[len("git version "):])))
    nvidia = shutil.which("nvidia-smi")
    require(nvidia is not None)
    metrics.update(gpu_fields(command(nvidia, "--query-gpu=name,memory.total,memory.free,driver_version",
                                     "--format=csv,noheader,nounits")))
    nvcc = shutil.which("nvcc")
    metrics["NVCC_ON_PATH"] = int(nvcc is not None)
    toolkit = (0, 0, 0)
    if nvcc:
        text = command(nvcc, "--version")
        match = re.search(r"\bV(\d+\.\d+\.\d+)", text)
        require(match is not None)
        toolkit = version(match.group(1))
    metrics.update(version_fields("NVCC", toolkit))
    try:
        torch_version = importlib.metadata.version("torch")
    except importlib.metadata.PackageNotFoundError:
        metrics["TORCH_DISTRIBUTION_PRESENT"] = 0
        torch = (0, 0, 0)
    else:
        metrics["TORCH_DISTRIBUTION_PRESENT"] = 1
        torch = version(torch_version)
    metrics.update(version_fields("TORCH", torch))
    return validate(metrics)
