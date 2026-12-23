"""CPU fixtures for immutable operator-reported runtime evidence."""
import unittest
from tools import runtime_qualification as r
from tools import gogit as g


class RuntimeQualificationTests(unittest.TestCase):
    def test_operator_evidence(self):
        self.assertEqual(r.validate(r.EXPECTED), r.EXPECTED)
        self.assertEqual(r.EXPECTED["CI_LIVE_HOST_VERIFIED"], 0)
        self.assertEqual(r.EXPECTED["CI_GPU_PROBE_RERUN"], 0)

    def test_missing_unknown_and_bool_metrics_rejected(self):
        for bad in ({k: v for k, v in r.EXPECTED.items() if k != "BF16_RUNTIME_PASS"},
                    {**r.EXPECTED, "UNKNOWN": 1}, {**r.EXPECTED, "BF16_RUNTIME_PASS": True}):
            with self.assertRaises(ValueError):
                r.validate(bad)

    def test_failed_or_unsafe_evidence_rejected(self):
        for key, value in (("CUDA_RUNTIME_PASS", 0), ("BF16_RUNTIME_PASS", 0),
                           ("VRAM_FREE_BEFORE_MIB", 1), ("VRAM_FREE_AFTER_MIB", 1666),
                           ("INFERENCE_SERVICE_PASS", 0), ("V87_STARTED", 1),
                           ("TRAINER_IMPORTED", 1), ("CORPUS_ACCESS", 1),
                           ("CHECKPOINT_ACCESS", 1), ("CI_LIVE_HOST_VERIFIED", 1)):
            with self.subTest(key=key):
                with self.assertRaises(ValueError):
                    r.validate({**r.EXPECTED, key: value})

    def test_report_is_not_authorization(self):
        data = {**dict.fromkeys(g.CI_FLAGS, 1), "CI_RUN_ID": 1, "CI_RUN_ATTEMPT": 1,
                "CI_EVENT_CODE": 1, "CI_PYTHON_MAJOR": 3, "CI_PYTHON_MINOR": 12,
                "CI_PYTHON_PATCH": 3, "CI_PACKAGE_INSTALL_STARTED": 0}
        report = g.build_ci_report("a"*40, {k: "b"*64 for k in g.RUNTIME_INPUTS},
                                   1, 0, data, g.STEP_03, r.EXPECTED)
        g.validate_report(report)
        for key in ("TRAINING_AUTHORIZED", "TRAINING_STARTED", "V87_STARTED", "REAL_PERMIT_CREATED"):
            self.assertEqual(report["metrics"][key], 0)
        self.assertEqual(report["metrics"]["RUNTIME_QUALIFICATION_PASS"], 1)
        self.assertEqual(report["next_action"], g.NEXT_03)
