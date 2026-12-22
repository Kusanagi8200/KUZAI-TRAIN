from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools import final_audit as f
from tools import gogit as g
from test_ci import fixture_env
from test_python_env import IDENTITY, metrics as python_metrics
from tools import gogit_ci


def proof_fixture():
    data = gogit_ci.environment(fixture_env(), "a" * 40, False, (3, 12, 3))
    proof = g.build_ci_report("a" * 40, dict.fromkeys(g.F_CI_INPUTS, "b" * 64), 40, 0, data, g.STEP_F_CI)
    receipt = {"schema_version": 1, "run_id": data["CI_RUN_ID"], "run_attempt": 1, "job_id": 123,
               "workflow_id": 456, "source_commit": proof["source_commit"],
               "report_sha256": g.sha256(g.serialize(proof)), "event": "push", "conclusion": "success"}
    return proof, receipt


def final_metrics():
    return {**python_metrics(), **dict.fromkeys(f.FLAGS, 1), "HISTORY_REPORTS_VERIFIED": 5,
            "HISTORY_INPUT_HASHES_VERIFIED": sum(len(g.STEP_INPUTS[s]) for s in f.HISTORY),
            "CI_PROOF_INPUTS_VERIFIED": len(g.F_CI_INPUTS), "CI_PROOF_RUN_ID": 123456,
            "CI_PROOF_RUN_ATTEMPT": 1, "CI_PROOF_JOB_ID": 123}


class FinalTests(unittest.TestCase):
    def test_receipt_requires_same_run_source_and_bytes(self):
        proof, receipt = proof_fixture()
        self.assertEqual(f.verify_receipt(proof, receipt)["CI_PROOF_JOB_ID"], 123)
        for field, value in (("run_id", 9), ("source_commit", "c"*40), ("report_sha256", "d"*64),
                             ("conclusion", "failure"), ("job_id", 0), ("event", "pull_request")):
            with self.assertRaises((ValueError, RuntimeError)):
                f.verify_receipt(proof, {**receipt, field: value})

    def test_final_report_requires_all_prior_checks(self):
        m = final_metrics()
        report = g.build_report("a"*40, dict.fromkeys(g.F_INPUTS, "b"*64), 40, 0,
                                g.SCOPES[g.STEP_F], g.STEP_F, dict.fromkeys(g.B_CHECKS, 1), m, IDENTITY)
        g.validate_report(report)
        self.assertEqual(report["metrics"]["FOUNDATION_PASS"], 1)
        self.assertEqual(report["metrics"]["TRAINING_AUTHORIZED"], 0)
        self.assertEqual(report["next_action"], g.NEXT_F)
        self.assertIn(b"GPU_MODEL=NVIDIA GeForce RTX 5060 Laptop GPU", g.render(report))
        for key in ("HISTORY_PASS", "CI_PROOF_SHA256_PASS", "VENV_PREVIOUS_MATCH_PASS"):
            with self.assertRaises(ValueError):
                f.validate({**m, key: 0})

    def test_verify_source_pins_raw_git_blob_and_current_bytes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            def git(*args):
                return subprocess.check_output(["git", *args], cwd=root, stderr=subprocess.PIPE, text=True).strip()
            git("init", "--template=", "-b", "main")
            git("config", "user.name", "Fixture")
            git("config", "user.email", "fixture@example.invalid")
            git("config", "commit.gpgsign", "false")
            git("config", "core.hooksPath", "/dev/null")
            original = b"fixture\n"
            (root / "fixture").write_bytes(original)
            git("add", "fixture")
            git("commit", "-m", "fixture")
            source = git("rev-parse", "HEAD")
            report = {"source_commit": source, "input_sha256": {"fixture": g.sha256(original)}}
            self.assertEqual(f.verify_source(root, report, source, current=True), 1)
            (root / "fixture").write_bytes(b"changed\n")
            self.assertEqual(f.verify_source(root, report, source), 1)
            with self.assertRaises(ValueError):
                f.verify_source(root, report, source, current=True)

    def test_final_tests_fail_before_live_probe(self):
        with patch.object(g, "initialization_preflight", return_value=("a"*40, dict.fromkeys(g.B_CHECKS, 1))), \
             patch.object(g, "selftest", return_value=({}, 40, 1)), patch.object(f, "collect") as collect:
            with self.assertRaisesRegex(RuntimeError, "FINAL_AUDIT_SELFTEST_FAILED"):
                g.run_check(Path("/unused"), g.STEP_F)
            collect.assert_not_called()

    def test_docs_signature_and_long_dash_gate(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "docs").mkdir()
            sign = "##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**\n"
            readme = "#### **`KUZAI-TRAIN`**\n\n[![GITHUB](fixture)](fixture)\n\n" + sign
            (root / "README.md").write_text(readme)
            (root / "docs/GOGIT.md").write_text("#### **`GOGIT`**\n\n" + sign)
            f.verify_docs(root)
            (root / "README.md").write_text(readme.replace("[![GITHUB]", "\u2014[![GITHUB]"))
            with self.assertRaises(ValueError):
                f.verify_docs(root)


if __name__ == "__main__":
    unittest.main()
