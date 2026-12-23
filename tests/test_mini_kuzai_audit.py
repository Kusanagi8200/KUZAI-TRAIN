"""Fixture-only tests for the STEP 02B source-review contract."""
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import gogit as g, gogit_ci as ci, mini_kuzai_audit as audit
from test_ci import fixture_env

ROOT = Path(__file__).resolve().parents[1]


class MiniKuzaiAuditTests(unittest.TestCase):
    def evidence(self):
        return (ROOT / audit.EVIDENCE_PATH).read_bytes()

    def test_pinned_source_manifest(self):
        data = audit.verify_manifest(self.evidence())
        self.assertEqual(data["MODEL_PARAMETERS"], 1184512)
        self.assertEqual(data["SOURCE_FILES_REVIEWED"], 20)
        self.assertEqual(data["HISTORICAL_V81_WINDOW_CLOSED"], 1)
        self.assertEqual(data["HISTORICAL_V86_PEAK_MEMORY_AVAILABLE"], 0)

    def test_tampering_fails(self):
        for raw in (self.evidence() + b" ", b"{}"):
            with self.assertRaisesRegex(g.GogitError, "SOURCE_EVIDENCE_SHA_MISMATCH"):
                audit.verify_manifest(raw)

    def test_all_live_activity_guards_reject_nonzero(self):
        data = audit.verify_manifest(self.evidence())
        for key in ("EXTERNAL_SOURCE_RECHECK_IN_CI", "MINI_KUZAI_WRITES",
                    "TRAINER_IMPORTED", "CORPUS_ACCESS", "CHECKPOINT_ACCESS",
                    "RUNTIME_MEASURED", "V87_STARTED"):
            with self.assertRaises(ValueError):
                audit.validate({**data, key: 1})

    def test_gogit_report_is_distinct_from_02a(self):
        data = ci.environment(fixture_env(), "a"*40, False, (3, 12, 3))
        report = g.build_ci_report("a"*40, dict.fromkeys(g.MINI_AUDIT_INPUTS, "b"*64),
                                   50, 0, data, g.STEP_02B,
                                   audit.verify_manifest(self.evidence()))
        g.validate_report(report)
        self.assertEqual(report["step_id"], g.STEP_02B)
        self.assertEqual(report["next_action"], g.NEXT_02B)
        self.assertEqual(report["metrics"]["MINI_KUZAI_AUDIT_PASS"], 1)
        for key in ("TRAINING_AUTHORIZED", "TRAINING_STARTED", "BLIND_ACCESS",
                    "MODEL_DOWNLOAD_STARTED", "SERVICE_RESTARTED", "V87_STARTED"):
            self.assertEqual(report["metrics"][key], 0)
            changed = copy.deepcopy(report)
            changed["metrics"][key] = 1
            with self.assertRaises((ValueError, RuntimeError)):
                g.validate_report(changed)

    def test_previous_02a_source_verified(self):
        from tools import final_audit
        with patch.object(g, "historical_step", return_value={"source_commit": "a"*40}) as prior, \
             patch.object(final_audit, "verify_source") as verify:
            self.assertEqual(audit.collect(ROOT, "b"*40), audit.verify_manifest(self.evidence()))
            prior.assert_called_once_with(ROOT, g.STEP_02A)
            verify.assert_called_once_with(ROOT, {"source_commit": "a"*40}, "b"*40)
