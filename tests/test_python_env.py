import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

from tools import gogit as g
from tools import python_env as p
from test_inventory import fixture_metrics


IDENTITY = {"model": "NVIDIA GeForce RTX 5060 Laptop GPU", "pci_device_id": "0x2D1810DE"}


def metrics():
    return {**dict.fromkeys(p.FLAGS, 1), "VENV_PYTHON_MAJOR": 3, "VENV_PYTHON_MINOR": 12,
            "VENV_PYTHON_PATCH": 3, "VENV_PIP_MAJOR": 24, "VENV_PIP_MINOR": 0, "VENV_PIP_PATCH": 0,
            "VENV_TORCH_PRESENT": 0, "GPU_COUNT": 1, "GPU_VRAM_TOTAL_MIB": 8192}


class PythonEnvTests(unittest.TestCase):
    def test_exact_model_and_pci_vendor(self):
        prior = {"GPU_COUNT": 1, "GPU_VRAM_TOTAL_MIB": 8192}
        values, identity = p.parse_gpu("NVIDIA GeForce RTX 5060 Laptop GPU, 0x2d1810de, 8192", prior)
        self.assertEqual(identity, IDENTITY)
        self.assertEqual(values["GPU_MODEL_VERIFIED"], 1)
        self.assertEqual(values["GPU_INVENTORY_MATCH"], 1)

    def test_invalid_identity_and_changed_capacity(self):
        prior = {"GPU_COUNT": 1, "GPU_VRAM_TOTAL_MIB": 8192}
        for bad in ("untrusted, 0x2d1810de, 8192", "NVIDIA GeForce RTX 5060, 0x2d181234, 8192",
                    "NVIDIA GeForce RTX 5060, 0x2d1810de, 4096"):
            with self.assertRaises(ValueError):
                p.parse_gpu(bad, prior)
        with self.assertRaises(ValueError):
            p.validate_identity({**IDENTITY, "serial": "fixture"})

    def test_metrics_strict_and_no_torch(self):
        self.assertEqual(p.validate(metrics()), metrics())
        for bad in ({"VENV_TORCH_PRESENT": 1}, {"VENV_PREFIX_PASS": 0}, {"VENV_PATH_PASS": True}):
            with self.assertRaises(ValueError):
                p.validate({**metrics(), **bad})

    def test_probe_rejects_external_system_site(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            env = root / ".venv"
            (env / "bin").mkdir(parents=True)
            (env / "bin/python").write_text("fixture")
            (env / "pyvenv.cfg").write_text("include-system-site-packages = true\n")
            with patch.object(p.inventory, "command") as command:
                with self.assertRaises(ValueError):
                    p.probe_venv(root)
                command.assert_not_called()

    def test_probe_fixed_queries_and_isolation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            env = root / ".venv"
            (env / "bin").mkdir(parents=True)
            (env / "bin/python").write_text("fixture")
            (env / "pyvenv.cfg").write_text("include-system-site-packages = false\n")
            result = dict.fromkeys(("prefix_pass", "base_distinct", "executable_pass", "user_site_disabled",
                                    "external_site_free", "pip_inside"), 1)
            result.update(python_version=list(sys.version_info[:3]), pip_version="24.0", torch_present=0)
            with patch.object(p.inventory, "command", side_effect=[json.dumps(result), "pip 24.0 from fixture"]) as command:
                values = p.probe_venv(root)
                self.assertEqual(values["PIP_CLI_PASS"], 1)
                self.assertEqual(command.call_count, 2)
                self.assertEqual(command.call_args_list[1].args[1:], ("-I", "-B", "-m", "pip", "--version"))

    def test_d_report_and_predecessor_immutable(self):
        a = g.build_report("a"*40, {name: "b"*64 for name in g.INPUTS}, 12, 0, "ISOLATED_DEVELOPMENT")
        b = g.build_report("c"*40, {name: "d"*64 for name in g.INPUTS}, 16, 0,
                           g.SCOPES[g.STEP_B], g.STEP_B, dict.fromkeys(g.B_CHECKS, 1))
        c = g.build_report("e"*40, {name: "f"*64 for name in g.C_INPUTS}, 24, 0,
                           g.SCOPES[g.STEP_C], g.STEP_C, dict.fromkeys(g.B_CHECKS, 1), fixture_metrics())
        d = g.build_report("1"*40, {name: "2"*64 for name in g.D_INPUTS}, 30, 0,
                           g.SCOPES[g.STEP_D], g.STEP_D, dict.fromkeys(g.B_CHECKS, 1), metrics(), IDENTITY)
        g.validate_report(d)
        self.assertIn(b"GPU_MODEL=NVIDIA GeForce RTX 5060 Laptop GPU", g.render(d))
        self.assertEqual(d["next_action"], g.NEXT_D)
        self.assertEqual(d["metrics"]["TRAINING_STARTED"], 0)
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            for report in (a, b, c):
                g.store_report(root, report, root / "backups")
            self.assertEqual(g.previous_step(root, g.STEP_C), c)
            g.store_report(root, d, root / "backups")
            for report in (a, b, c, d):
                history = root / "reports/assistant-results/history" / (report["step_id"] + ".json")
                self.assertEqual(history.read_bytes(), g.serialize(report))

    def test_d_fails_before_probe_when_tests_fail(self):
        with patch.object(g, "initialization_preflight", return_value=("a"*40, dict.fromkeys(g.B_CHECKS, 1))), \
             patch.object(g, "selftest", return_value=({}, 30, 1)), patch.object(p, "collect") as collect:
            with self.assertRaisesRegex(RuntimeError, "PYTHON_QUALIFICATION_SELFTEST_FAILED"):
                g.run_check(Path("/unused"), g.STEP_D)
            collect.assert_not_called()


if __name__ == "__main__":
    unittest.main()
