import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import gogit as g
from tools import inventory as i


def fixture_metrics():
    m = dict.fromkeys(i.MAX, 0)
    m.update(CPU_LOGICAL=20, CPU_PHYSICAL=14, CPU_I9_13900H_PRESENT=1,
             RAM_TOTAL_MIB=32000, RAM_AVAILABLE_MIB=17000, DISK_TOTAL_GIB=900,
             DISK_FREE_GIB=400, GPU_COUNT=1, GPU_RTX_5060_COUNT=1,
             GPU_VRAM_TOTAL_MIB=8192, GPU_VRAM_FREE_MIB=3000, DRIVER_MAJOR=580,
             DRIVER_MINOR=178, DRIVER_PATCH=4, OS_UBUNTU=1, OS_MAJOR=24, OS_MINOR=4,
             KERNEL_MAJOR=6, PYTHON_MAJOR=3, PYTHON_MINOR=12, GIT_MAJOR=2,
             PYTHON_VENV_AVAILABLE=1)
    return m


class InventoryTests(unittest.TestCase):
    def test_cpu_parser(self):
        text = "model name: Intel(R) Core(TM) i9-13900H\nphysical id: 0\ncore id: 1\n\nphysical id: 0\ncore id: 1\n\nphysical id: 0\ncore id: 2\n"
        self.assertEqual(i.cpu_fields(text, 3), {"CPU_LOGICAL": 3, "CPU_PHYSICAL": 2,
                                                "CPU_I9_13900H_PRESENT": 1})

    def test_memory_parser_and_missing_available(self):
        self.assertEqual(i.memory_fields("MemTotal: 1048576 kB\nMemAvailable: 524288 kB\n"),
                         {"RAM_TOTAL_MIB": 1024, "RAM_AVAILABLE_MIB": 512})
        with self.assertRaises(ValueError):
            i.memory_fields("MemTotal: 1024 kB")

    def test_gpu_parser_and_no_private_identifiers(self):
        data = i.gpu_fields("NVIDIA GeForce RTX 5060, 8192, 3000, 580.178.04\n")
        self.assertEqual(data["GPU_RTX_5060_COUNT"], 1)
        self.assertEqual(data["GPU_VRAM_TOTAL_MIB"], 8192)
        self.assertEqual(data["DRIVER_PATCH"], 4)
        self.assertTrue(all(type(v) is int for v in data.values()))
        with self.assertRaises(ValueError):
            i.gpu_fields("invalid, 8192, 9000, 580.1.0")
        with self.assertRaises(ValueError):
            i.gpu_fields("")

    def test_os_and_version_parser(self):
        self.assertEqual(i.version("3.12.3+local"), (3, 12, 3))
        self.assertEqual(i.os_fields('ID=ubuntu\nVERSION_ID="24.04"\n', "6.8.0-generic"),
                         {"OS_UBUNTU": 1, "OS_MAJOR": 24, "OS_MINOR": 4,
                          "KERNEL_MAJOR": 6, "KERNEL_MINOR": 8, "KERNEL_PATCH": 0})

    def test_metric_allowlist_and_consistency(self):
        m = fixture_metrics()
        self.assertEqual(i.validate(m), m)
        for key, invalid in (("GPU_VRAM_FREE_MIB", 9000), ("RAM_AVAILABLE_MIB", 32001),
                             ("TORCH_MAJOR", 2), ("CPU_LOGICAL", True), ("DISK_FREE_GIB", 901)):
            with self.assertRaises(ValueError):
                i.validate({**m, key: invalid})
        with self.assertRaises(ValueError):
            i.validate({**m, "PRIVATE_CONTENT": "fixture"})

    def test_c_report_schema_and_history(self):
        a = g.build_report("a" * 40, {name: "b" * 64 for name in g.INPUTS}, 16, 0,
                           "ISOLATED_DEVELOPMENT")
        b = g.build_report("c" * 40, {name: "d" * 64 for name in g.INPUTS}, 16, 0,
                           "FHC2_LOCAL_INITIALIZATION", g.STEP_B, dict.fromkeys(g.B_CHECKS, 1))
        c = g.build_report("e" * 40, {name: "f" * 64 for name in g.C_INPUTS}, 22, 0,
                           "FHC2_READONLY_INVENTORY", g.STEP_C, dict.fromkeys(g.B_CHECKS, 1), fixture_metrics())
        g.validate_report(c)
        self.assertEqual(c["next_action"], g.NEXT_C)
        self.assertEqual(c["metrics"]["INVENTORY_PASS"], 1)
        self.assertEqual(c["metrics"]["TRAINING_STARTED"], 0)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            backups = root / "backups"
            g.store_report(root, a, backups)
            g.store_report(root, b, backups)
            self.assertEqual(g.previous_step(root, g.STEP_B), b)
            g.store_report(root, c, backups)
            r = root / "reports/assistant-results"
            self.assertEqual(json.loads((r / "latest.json").read_bytes()), c)
            self.assertEqual((r / "history" / (g.STEP + ".json")).read_bytes(), g.serialize(a))
            self.assertEqual((r / "history" / (g.STEP_B + ".json")).read_bytes(), g.serialize(b))

    def test_c_audit_fails_closed_before_probe(self):
        with patch.object(g, "initialization_preflight", return_value=("a" * 40, dict.fromkeys(g.B_CHECKS, 1))), \
             patch.object(g, "selftest", return_value=({}, 22, 1)), \
             patch.object(i, "collect") as collect:
            with self.assertRaisesRegex(RuntimeError, "INVENTORY_SELFTEST_FAILED"):
                g.run_check(Path("/unused"), g.STEP_C)
            collect.assert_not_called()

    def test_collection_only_uses_fixed_readonly_queries(self):
        fixtures = {"/proc/cpuinfo": "model name: i9-13900H\nphysical id: 0\ncore id: 0\n",
                    "/proc/meminfo": "MemTotal: 1048576 kB\nMemAvailable: 524288 kB\n",
                    "/etc/os-release": "ID=ubuntu\nVERSION_ID=24.04\n"}
        outputs = {("git", "--version"): "git version 2.43.0",
                   ("/fixture/nvidia-smi", "--query-gpu=name,memory.total,memory.free,driver_version",
                    "--format=csv,noheader,nounits"): "NVIDIA GeForce RTX 5060, 8192, 3000, 580.178.04"}
        with patch.object(i.Path, "read_text", autospec=True, side_effect=lambda p: fixtures[str(p)]), \
             patch.object(i.os, "cpu_count", return_value=2), \
             patch.object(i.shutil, "disk_usage", return_value=type("Disk", (), {"total": 10*i.GIB, "free": 5*i.GIB})()), \
             patch.object(i.shutil, "which", side_effect=lambda n: "/fixture/nvidia-smi" if n == "nvidia-smi" else None), \
             patch.object(i, "command", side_effect=lambda *args: outputs[args]) as command, \
             patch.object(i.importlib.metadata, "version", side_effect=i.importlib.metadata.PackageNotFoundError):
            data = i.collect(Path("/unused"))
        self.assertEqual(command.call_count, 2)
        self.assertEqual(data["GPU_COUNT"], 1)
        self.assertEqual(data["NVCC_ON_PATH"], 0)
        self.assertEqual(data["TORCH_DISTRIBUTION_PRESENT"], 0)


if __name__ == "__main__":
    unittest.main()
