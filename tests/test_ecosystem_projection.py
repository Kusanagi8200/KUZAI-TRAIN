"""CPU tests for historical projection and strict receipt provenance."""
import copy
from pathlib import Path
import unittest
from tools import ecosystem_projection as p
from tools import gogit as g, gogit_sync, final_audit

ROOT = Path(__file__).resolve().parents[1]


class ProjectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.snapshot, cls.count = p.build(ROOT, g.git(ROOT, "rev-parse", "HEAD"))

    def test_pinned_public_projection(self):
        self.assertEqual(self.count, 10)
        self.assertEqual(self.snapshot["live_training_state"], "UNKNOWN")
        self.assertEqual(self.snapshot["live_resource_state"], "UNKNOWN")
        self.assertEqual(self.snapshot["qualification"]["historical_gpu_free_mib"], 1667)
        self.assertIs(self.snapshot["historical"], True)

    def test_foreign_or_live_scope_denied(self):
        for key, value in (("project", "Mini-Kuzai"), ("historical", False),
                           ("live_training_state", "STOPPED"), ("live_resource_state", "AVAILABLE"),
                           ("schema_version", True)):
            with self.assertRaises(g.GogitError):
                p.validate_snapshot({**self.snapshot, key: value})

    def test_unknown_fields_and_metric_type_denied(self):
        for key, value in (("private", "fixture"), ("cpu_tests_passed", True),
                           ("training_started_in_technical_step", 1)):
            data = copy.deepcopy(self.snapshot)
            data["qualification"][key] = value
            with self.assertRaises(g.GogitError):
                p.validate_snapshot(data)

    def test_source_manifest_tamper(self):
        with self.assertRaises(g.GogitError):
            p.verify_manifest((ROOT / p.MANIFEST).read_bytes() + b" ")

    def test_receipt_cross_binding_and_tamper(self):
        raw = final_audit.git_blob(ROOT, p.RECEIPT_COMMIT, p.RECEIPT_HISTORY + ".json")
        txt = final_audit.git_blob(ROOT, p.RECEIPT_COMMIT, p.RECEIPT_HISTORY + ".txt")
        producer = final_audit.git_blob(ROOT, p.RECEIPT_SOURCE, gogit_sync.PUBLISHER)
        report = g.historical_step(ROOT, g.STEP_04B)
        for args in ((raw+b" ", txt, report, producer), (raw, txt+b" ", report, producer),
                     (raw, txt, report, producer+b" ")):
            with self.assertRaises(g.GogitError):
                p.verify_receipt(*args)
