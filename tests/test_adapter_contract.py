"""Synthetic contract fixtures. No real trainer or host state is accessed."""
import ast
import copy
from pathlib import Path
import unittest
from unittest.mock import patch

from tools import adapter_contract as c, adapter_contract_audit as audit
from tools import gogit as g, gogit_ci as ci
from test_ci import fixture_env

ROOT = Path(__file__).resolve().parents[1]
NOW = 100000


def fixture(operation="REVIEW_START"):
    request = {
        "schema_version": 1, "scope": c.SCOPE, "project": c.PROJECT,
        "scientific_step": c.VERSION, "request_id": "fixture-0001",
        "operation": operation, "source_commit": c.SOURCE, "protocol_sha256": c.PROTOCOL,
        "data_manifest_sha256": c.DATA_MANIFEST, "entrypoint_id": c.ENTRYPOINT,
        "budget": dict(c.MAX_BUDGET), "execution_requested": False,
        "checkpoint_sha256": c.CHECKPOINT if operation == "REVIEW_RESUME" else None,
    }
    digest = c.request_digest(request)
    permit = {"scope": c.SCOPE, "issuer": "FIXTURE_OPERATOR", "request_sha256": digest,
              "issued_at": NOW - 10, "expires_at": NOW + 20,
              "training_authorized": False, "status": "FIXTURE_REVIEW_ONLY"}
    receipt = {"scope": c.SCOPE, "project": c.PROJECT, "request_sha256": digest,
               "status": "FIXTURE_NOT_PUBLISHED"}
    evidence = {
        "schema_version": 1, "scope": c.SCOPE, "project": c.PROJECT,
        "permit": permit, "permit_sha256": c.canonical_digest(permit),
        "start_receipt": receipt, "start_receipt_sha256": c.canonical_digest(receipt),
        "source": {k: request[k] for k in c.SOURCE_KEYS},
        "resource": {"observed_at": NOW - 5, "total_mib": 4096, "free_mib": 2048,
                     "required_mib": 256, "reserve_mib": c.RESERVE_MIB, "exclusive": True},
        "checkpoint": {"scope": c.SCOPE, "sha256": c.CHECKPOINT, "identity_verified": True}
            if operation == "REVIEW_RESUME" else None,
        "active_lock": False, "previously_consumed": False,
    }
    return request, evidence


class AdapterContractTests(unittest.TestCase):
    def assert_result(self, result, status, reason):
        self.assertEqual(result["status"], status)
        self.assertEqual(result["reason"], reason)
        self.assertEqual(set(result), {"status", "reason", "execution_authorized",
                         "training_authorized", "training_started", "v87_started",
                         "blind_access", "checkpoint_access"})
        for key in ("execution_authorized", "training_authorized", "training_started",
                    "v87_started", "blind_access", "checkpoint_access"):
            self.assertIs(result[key], False)

    def deny(self, request, evidence, reason, now=NOW):
        self.assert_result(c.review(request, evidence, now=now), "DENIED", reason)

    def test_start_review_is_metadata_only(self):
        r, e = fixture()
        self.assert_result(c.review(r, e, now=NOW), "METADATA_REVIEW_PASS", "FIXTURE_ONLY")

    def test_resume_review_is_metadata_only(self):
        r, e = fixture("REVIEW_RESUME")
        self.assert_result(c.review(r, e, now=NOW), "METADATA_REVIEW_PASS", "FIXTURE_ONLY")

    def test_real_scope_and_foreign_project_denied(self):
        for key, value in (("scope", "PRODUCTION"), ("project", "OTHER"), ("schema_version", True)):
            r, e = fixture()
            r[key] = value
            self.deny(r, e, "REQUEST_IDENTITY")

    def test_v87_and_historical_versions_denied(self):
        for value in ("V87", "V62", "V81", "V86"):
            r, e = fixture()
            r["scientific_step"] = value
            self.deny(r, e, "SCIENTIFIC_STEP_DENIED")

    def test_execution_and_live_operations_denied(self):
        for key, value in (("execution_requested", True), ("operation", "START"),
                           ("operation", "RESUME"), ("operation", "EXECUTE")):
            r, e = fixture()
            r[key] = value
            self.deny(r, e, "EXECUTION_DENIED")

    def test_unexpected_command_path_or_blind_field_denied(self):
        for key in ("argv", "command", "run_dir", "blind_access", "training_authorized"):
            r, e = fixture()
            r[key] = True
            self.deny(r, e, "REQUEST_SCHEMA")

    def test_missing_fields_and_wrong_type_denied(self):
        r, e = fixture()
        del r["request_id"]
        self.deny(r, e, "REQUEST_SCHEMA")
        self.deny([], e, "REQUEST_SCHEMA")
        r, e = fixture()
        e["permit"] = None
        self.deny(r, e, "PERMIT_SCHEMA")

    def test_wrong_entrypoint_or_digest_denied(self):
        for key in ("source_commit", "protocol_sha256", "data_manifest_sha256", "entrypoint_id"):
            r, e = fixture()
            r[key] = "unknown"
            self.deny(r, e, "SOURCE_SCOPE")

    def test_budgets_are_hard_bounded(self):
        for value in (0, -1, 6, True, 1.0, "1"):
            r, e = fixture()
            r["budget"]["optimizer_steps"] = value
            self.deny(r, e, "BUDGET_EXCEEDED")

    def test_permit_training_or_foreign_issuer_denied(self):
        for key, value in (("training_authorized", True), ("issuer", "OTHER"),
                           ("scope", "PRODUCTION"), ("status", "AUTHORIZED")):
            r, e = fixture()
            e["permit"][key] = value
            e["permit_sha256"] = c.canonical_digest(e["permit"])
            self.deny(r, e, "PERMIT_SCOPE")

    def test_tampered_permit_or_request_denied(self):
        r, e = fixture()
        e["permit_sha256"] = "0" * 64
        self.deny(r, e, "PERMIT_BINDING")
        r, e = fixture()
        r["budget"]["optimizer_steps"] -= 1
        self.deny(r, e, "PERMIT_BINDING")

    def test_expired_future_or_overlong_permit_denied(self):
        for issued, expires in ((NOW - 10, NOW), (NOW + 1, NOW + 20),
                                (NOW - 1, NOW + c.MAX_PERMIT_SECONDS)):
            r, e = fixture()
            e["permit"].update(issued_at=issued, expires_at=expires)
            e["permit_sha256"] = c.canonical_digest(e["permit"])
            self.deny(r, e, "PERMIT_EXPIRED_OR_INVALID")

    def test_replay_denied(self):
        r, e = fixture()
        e["previously_consumed"] = True
        self.deny(r, e, "REPLAY_DENIED")

    def test_receipt_missing_or_tampered_denied(self):
        r, e = fixture()
        e["start_receipt"] = None
        self.deny(r, e, "RECEIPT_SCHEMA")
        r, e = fixture()
        e["start_receipt"]["status"] = "PUBLISHED"
        e["start_receipt_sha256"] = c.canonical_digest(e["start_receipt"])
        self.deny(r, e, "RECEIPT_BINDING")

    def test_source_metadata_mismatch_denied(self):
        r, e = fixture()
        e["source"]["source_commit"] = "0" * 40
        self.deny(r, e, "SOURCE_MISMATCH")

    def test_active_lock_denied(self):
        r, e = fixture()
        e["active_lock"] = True
        self.deny(r, e, "LOCK_ACTIVE")

    def test_stale_or_future_resource_denied(self):
        for observed in (NOW - 31, NOW + 1):
            r, e = fixture()
            e["resource"]["observed_at"] = observed
            self.deny(r, e, "RESOURCE_STALE")

    def test_resource_capacity_and_reserve_guards(self):
        r, e = fixture()
        e["resource"]["free_mib"] = 1279
        self.deny(r, e, "RESOURCE_INSUFFICIENT")
        r, e = fixture()
        e["resource"]["free_mib"] = 4097
        self.deny(r, e, "RESOURCE_INVALID")
        r, e = fixture()
        e["resource"]["reserve_mib"] = 0
        self.deny(r, e, "RESOURCE_INVALID")
        r, e = fixture()
        e["resource"]["exclusive"] = False
        self.deny(r, e, "RESOURCE_NOT_EXCLUSIVE")

    def test_checkpoint_identity_bound_and_start_has_none(self):
        r, e = fixture("REVIEW_RESUME")
        e["checkpoint"]["sha256"] = "0" * 64
        self.deny(r, e, "CHECKPOINT_MISMATCH")
        r, e = fixture("REVIEW_RESUME")
        e["checkpoint"]["identity_verified"] = False
        self.deny(r, e, "CHECKPOINT_MISMATCH")
        r, e = fixture()
        e["checkpoint"] = {"path": "/not/read"}
        self.deny(r, e, "CHECKPOINT_UNEXPECTED")

    def test_pure_reference_has_no_execution_imports(self):
        tree = ast.parse((ROOT / "tools/adapter_contract.py").read_text(encoding="utf-8"))
        imports = [n for n in ast.walk(tree) if isinstance(n, (ast.Import, ast.ImportFrom))]
        self.assertEqual({a.name for n in imports for a in n.names}, {"hashlib", "json"})
        self.assertFalse(any(isinstance(n, ast.Call) and isinstance(n.func, ast.Name)
                             and n.func.id in ("open", "exec", "eval", "__import__")
                             for n in ast.walk(tree)))

    def test_gogit_report_preserves_guards(self):
        env = ci.environment(fixture_env(), "a"*40, False, (3, 12, 3))
        report = g.build_ci_report("a"*40, dict.fromkeys(g.ADAPTER_CONTRACT_INPUTS, "b"*64),
                                   72, 0, env, g.STEP_02C, audit.metrics())
        g.validate_report(report)
        self.assertEqual(report["step_id"], g.STEP_02C)
        self.assertEqual(report["next_action"], g.NEXT_02C)
        for key in ("TRAINING_AUTHORIZED", "TRAINING_STARTED", "BLIND_ACCESS",
                    "MODEL_DOWNLOAD_STARTED", "SERVICE_RESTARTED", "V87_STARTED",
                    "CONTRACT_EXECUTION_AUTHORIZED", "MINI_KUZAI_WRITES",
                    "CHECKPOINT_ACCESS", "CORPUS_ACCESS", "REAL_PERMIT_CREATED"):
            self.assertEqual(report["metrics"][key], 0)
            changed = copy.deepcopy(report)
            changed["metrics"][key] = 1
            with self.assertRaises((ValueError, RuntimeError)):
                g.validate_report(changed)

    def test_collect_verifies_historical_02b_source(self):
        from tools import final_audit
        prior_report = {"source_commit": "a"*40}
        with patch.object(g, "historical_step", return_value=prior_report) as prior, \
             patch.object(final_audit, "verify_source") as verify:
            self.assertEqual(audit.collect(ROOT, "b"*40), audit.metrics())
            prior.assert_called_once_with(ROOT, g.STEP_02B)
            verify.assert_called_once_with(ROOT, prior_report, "b"*40)
