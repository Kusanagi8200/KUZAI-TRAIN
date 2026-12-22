"""Fixture-only tests for the planning model and GOGIT schema."""
import copy
import unittest
from unittest.mock import patch
from pathlib import Path

from tools import gogit as g, gogit_ci as ci, training_study as study
from test_ci import fixture_env


class StudyTests(unittest.TestCase):
    def data(self):
        return study.estimates(8151, 1667, 31776, 830)

    def test_exact_memory_arithmetic(self):
        m = self.data()
        self.assertEqual(m["FULL_ADAMW_500M_MIB"], 8584)
        self.assertEqual(m["FULL_ADAMW_1B_MIB"], 17167)
        self.assertEqual(m["LORA_BF16_RAW_1B_MIB"], 1908)
        self.assertEqual(m["QLORA_4BIT_RAW_3B_MIB"], 1431)
        self.assertEqual(m["SNAPSHOT_AFTER_RESERVE_MIB"], 643)
        self.assertEqual(m["TOTAL_AFTER_RESERVE_MIB"], 7127)
        self.assertEqual(m["SCENARIOS"], 7)
        self.assertEqual(m["RUNTIME_MEASURED"], 0)

    def test_capacity_is_not_availability(self):
        self.assertEqual(study.estimates(8151, 0, 31776, 830)["SNAPSHOT_AFTER_RESERVE_MIB"], 0)
        for args in ((8151, 8152, 1, 1), (0, 0, 1, 1), (8151, -1, 1, 1), (8151, True, 1, 1)):
            with self.assertRaises(ValueError):
                study.estimates(*args)

    def test_metrics_reject_tampering(self):
        self.assertEqual(study.validate(self.data()), self.data())
        for change in ({"QLORA_4BIT_RAW_1B_MIB": 1}, {"RUNTIME_MEASURED": 1},
                       {"SCENARIOS": 8}, {"PRIVATE_DATA": 0}, {"VRAM_RESERVE_MIB": 0}):
            with self.assertRaises(ValueError):
                study.validate({**self.data(), **change})

    def test_report_and_training_guards(self):
        data = ci.environment(fixture_env(), "a"*40, False, (3, 12, 3))
        report = g.build_ci_report("a"*40, dict.fromkeys(g.STUDY_INPUTS, "b"*64),
                                   45, 0, data, g.STEP_02A, self.data())
        g.validate_report(report)
        self.assertEqual(report["next_action"], g.NEXT_02A)
        self.assertEqual(report["metrics"]["STUDY_PASS"], 1)
        for key in ("TRAINING_AUTHORIZED", "TRAINING_STARTED", "BLIND_ACCESS",
                    "MODEL_DOWNLOAD_STARTED", "SERVICE_RESTARTED", "CI_PACKAGE_INSTALL_STARTED"):
            self.assertEqual(report["metrics"][key], 0)
            changed = copy.deepcopy(report)
            changed["metrics"][key] = 1
            with self.assertRaises(RuntimeError):
                g.validate_report(changed)

    def test_baseline_requires_matching_foundation(self):
        from tools import final_audit
        inv = {"source_commit": "a"*40, "metrics": {"GPU_VRAM_TOTAL_MIB": 8151,
               "GPU_VRAM_FREE_MIB": 1667, "GPU_COUNT": 1, "RAM_TOTAL_MIB": 31776, "DISK_FREE_GIB": 830}}
        final = {"source_commit": "b"*40, "metrics": {"FOUNDATION_PASS": 1,
                 "GPU_VRAM_TOTAL_MIB": 8151, "GPU_COUNT": 1, "VENV_TORCH_PRESENT": 0},
                 "gpu_identity": {"model": "NVIDIA GeForce RTX 5060 Laptop GPU", "pci_device_id": "0x2D1910DE"}}
        with patch.object(g, "historical_step", side_effect=[inv, final]), \
             patch.object(final_audit, "verify_source") as verify, patch.object(g, "git"):
            self.assertEqual(study.collect(Path("/unused"), "c"*40), self.data())
            self.assertEqual(verify.call_count, 2)
        final["metrics"]["GPU_VRAM_TOTAL_MIB"] = 8192
        with patch.object(g, "historical_step", side_effect=[inv, final]), \
             patch.object(final_audit, "verify_source"), patch.object(g, "git"):
            with self.assertRaisesRegex(RuntimeError, "FOUNDATION_MISMATCH"):
                study.collect(Path("/unused"), "c"*40)
