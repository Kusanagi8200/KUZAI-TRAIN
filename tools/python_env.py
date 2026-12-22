"""Qualify an existing isolated venv and query the GPU product identity, read only."""

import csv
import json
from pathlib import Path
import re
import shutil
import sys

from tools import inventory

FLAGS = ("VENV_PATH_PASS", "VENV_PREFIX_PASS", "VENV_BASE_DISTINCT_PASS",
         "VENV_EXECUTABLE_PASS", "VENV_SYSTEM_SITE_DISABLED", "VENV_USER_SITE_DISABLED",
         "VENV_EXTERNAL_SITE_FREE", "VENV_BASE_PYTHON_MATCH", "PIP_INSIDE_VENV_PASS",
         "PIP_CLI_PASS", "GPU_MODEL_VERIFIED", "GPU_INVENTORY_MATCH")
VERSIONS = ("VENV_PYTHON_MAJOR", "VENV_PYTHON_MINOR", "VENV_PYTHON_PATCH",
            "VENV_PIP_MAJOR", "VENV_PIP_MINOR", "VENV_PIP_PATCH")
METRICS = FLAGS + VERSIONS + ("VENV_TORCH_PRESENT", "GPU_VRAM_TOTAL_MIB", "GPU_COUNT")
PRODUCT = re.compile(r"NVIDIA (?:GeForce RTX [1-9]\d{3}(?: Ti)?(?: SUPER)?(?: Laptop GPU)?|"
                     r"RTX (?:A\d{4}|\d{4})(?: Ada Generation)?(?: Laptop GPU)?|"
                     r"RTX PRO \d{4} Blackwell(?: Laptop GPU| Workstation Edition| Max-Q Workstation Edition)?)")
PCI = re.compile(r"0x[0-9A-F]{4}10DE")

VENV_SCRIPT = r'''
import importlib.metadata as md
import importlib.util
import json
from pathlib import Path
import site
import sys
expected = Path(sys.argv[1])
inside = lambda p: Path(p).resolve().is_relative_to(expected)
pip = md.distribution("pip")
spec = importlib.util.find_spec("pip")
try:
    md.distribution("torch")
except md.PackageNotFoundError:
    torch = 0
else:
    torch = 1
print(json.dumps({
    "prefix_pass": int(Path(sys.prefix).resolve() == expected),
    "base_distinct": int(Path(sys.base_prefix).resolve() != expected),
    "executable_pass": int(Path(sys.executable) == expected / "bin/python"),
    "user_site_disabled": int(site.ENABLE_USER_SITE is False),
    "external_site_free": int(all(inside(p) for p in sys.path if {"site-packages", "dist-packages"}.intersection(Path(p).parts))),
    "pip_inside": int(inside(pip.locate_file("")) and spec is not None and spec.origin is not None and inside(spec.origin)),
    "python_version": list(sys.version_info[:3]),
    "pip_version": pip.version,
    "torch_present": torch,
}))
'''


def require(condition):
    if not condition:
        raise ValueError("Invalid isolated environment or GPU identity")


def validate_identity(identity):
    require(isinstance(identity, dict) and set(identity) == {"model", "pci_device_id"})
    require(isinstance(identity["model"], str) and PRODUCT.fullmatch(identity["model"]))
    require(isinstance(identity["pci_device_id"], str) and PCI.fullmatch(identity["pci_device_id"]))
    return dict(identity)


def validate(metrics):
    require(isinstance(metrics, dict) and set(metrics) == set(METRICS))
    require(all(type(v) is int for v in metrics.values()))
    require(all(metrics[key] == 1 for key in FLAGS))
    require(all(0 <= metrics[key] <= 9999 for key in VERSIONS))
    require(metrics["VENV_PYTHON_MAJOR"] >= 3 and metrics["VENV_PIP_MAJOR"] > 0)
    require(metrics["VENV_TORCH_PRESENT"] == 0 and metrics["GPU_COUNT"] == 1)
    require(0 < metrics["GPU_VRAM_TOTAL_MIB"] <= 10**8)
    return dict(metrics)


def parse_gpu(text, previous):
    rows = list(csv.reader(text.splitlines(), skipinitialspace=True))
    require(len(rows) == 1 and len(rows[0]) == 3)
    name, pci_id, memory = (v.strip() for v in rows[0])
    require(re.fullmatch(r"0[xX][0-9A-Fa-f]{8}", pci_id) and memory.isdigit())
    identity = validate_identity({"model": name, "pci_device_id": "0x" + pci_id[2:].upper()})
    total = int(memory)
    require(total > 0 and previous["GPU_COUNT"] == 1 and previous["GPU_VRAM_TOTAL_MIB"] == total)
    return {"GPU_MODEL_VERIFIED": 1, "GPU_INVENTORY_MATCH": 1,
            "GPU_VRAM_TOTAL_MIB": total, "GPU_COUNT": 1}, identity


def probe_venv(root):
    env = root / ".venv"
    require(env.is_dir() and env.resolve() == env)
    cfg = env / "pyvenv.cfg"
    executable = env / "bin/python"
    require(cfg.is_file() and cfg.resolve() == cfg and executable.is_file() and
            executable.resolve().is_relative_to(env))
    fields = dict(line.split("=", 1) for line in cfg.read_text().splitlines() if "=" in line)
    fields = {k.strip().lower(): v.strip().lower() for k, v in fields.items()}
    require(fields.get("include-system-site-packages") == "false")
    # -I makes PYTHONPATH and user-site settings irrelevant. No ML library is imported.
    raw = inventory.command(str(executable), "-I", "-B", "-c", VENV_SCRIPT, str(env))
    data = json.loads(raw)
    require(set(data) == {"prefix_pass", "base_distinct", "executable_pass", "user_site_disabled",
                         "external_site_free", "pip_inside", "python_version", "pip_version", "torch_present"})
    require(all(type(data[key]) is int and data[key] == 1 for key in
                ("prefix_pass", "base_distinct", "executable_pass", "user_site_disabled",
                 "external_site_free", "pip_inside")))
    require(data["python_version"] == list(sys.version_info[:3]) and data["torch_present"] == 0)
    pip_version = inventory.version(data["pip_version"])
    pip_cli = inventory.command(str(executable), "-I", "-B", "-m", "pip", "--version")
    match = re.match(r"^pip ([^ ]+) from ", pip_cli)
    require(match is not None and inventory.version(match.group(1)) == pip_version)
    return {**dict.fromkeys(FLAGS[:-2], 1),
            **inventory.version_fields("VENV_PYTHON", data["python_version"]),
            **inventory.version_fields("VENV_PIP", pip_version), "VENV_TORCH_PRESENT": 0}


def collect(root, previous):
    metrics = probe_venv(root)
    nvidia = shutil.which("nvidia-smi")
    require(nvidia is not None)
    result = inventory.command(nvidia, "--query-gpu=name,pci.device_id,memory.total",
                               "--format=csv,noheader,nounits")
    gpu, identity = parse_gpu(result, previous)
    return validate({**metrics, **gpu}), identity
