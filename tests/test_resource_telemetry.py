"""CPU fixtures for fail-closed resource and telemetry review."""
import unittest
from tools import resource_telemetry as r
from tools import adapter_contract as a
from tools import gogit as g
from tools import resource_telemetry_audit as audit


class ResourceTests(unittest.TestCase):
    def setUp(self):
        self.snapshot = dict(scope=r.SCOPE, observed_at=100, gpu_total_mib=8192,
                             gpu_free_mib=4096, ram_total_mib=32000,
                             ram_available_mib=20000, storage_free_mib=10000,
                             inference_healthy=True, target_gpu_in_use=False,
                             active_training=False, lock_state="FREE")
        self.policy = dict(scope=r.SCOPE, gpu_required_mib=3072, gpu_reserve_mib=1024,
                           ram_required_mib=4000, ram_reserve_mib=1000,
                           storage_required_mib=2000, storage_reserve_mib=1000)

    def review(self, **change):
        return r.review_resource({**self.snapshot, **change}, self.policy, now=100)

    def assert_no_authority(self, result):
        for key in ("execution_authorized", "training_authorized", "training_started",
                    "v87_started", "reservation_created", "lock_acquired", "stop_dispatched",
                    "service_modified", "blind_access", "checkpoint_access"):
            self.assertIs(result[key], False)

    def test_exact_capacity_pass_is_not_admission(self):
        result = self.review()
        self.assertEqual(result["status"], "RESOURCE_REVIEW_PASS")
        self.assert_no_authority(result)

    def test_contention_and_unknown_are_denied(self):
        for change in ({"target_gpu_in_use": True}, {"target_gpu_in_use": None},
                       {"active_training": True}, {"inference_healthy": False},
                       {"inference_healthy": None}, {"lock_state": "HELD"},
                       {"lock_state": "UNKNOWN"}):
            result = self.review(**change)
            self.assertEqual(result["status"], "DENIED")
            self.assert_no_authority(result)

    def test_capacity_shortages(self):
        for change in ({"gpu_free_mib": 4095}, {"ram_available_mib": 4999},
                       {"storage_free_mib": 2999}, {"gpu_free_mib": True},
                       {"gpu_free_mib": 8193}):
            self.assertEqual(self.review(**change)["status"], "DENIED")

    def test_stale_future_or_unknown_fields(self):
        for change in ({"observed_at": 69}, {"observed_at": 101}, {"scope": "LIVE"},
                       {"command": "fixture"}):
            self.assertEqual(self.review(**change)["status"], "DENIED")

    def test_policy_reserve_and_schema(self):
        for policy in ({**self.policy, "gpu_reserve_mib": 1023},
                       {**self.policy, "ram_required_mib": False},
                       {**self.policy, "authority": True}):
            self.assertEqual(r.review_resource(self.snapshot, policy, now=100)["status"], "DENIED")


class TelemetryTests(unittest.TestCase):
    def setUp(self):
        self.base = dict(scope=r.SCOPE, run_id="fixture-0001", sequence=0, observed_at=100,
                         state="PREPARING", optimizer_steps=0, exposure_tokens=0,
                         elapsed_seconds=0, gpu_total_mib=8192, gpu_used_mib=100,
                         ram_total_mib=32000, ram_used_mib=1000, stop_category="NONE")
        self.current = {**self.base, "sequence": 1, "observed_at": 101, "state": "RUNNING",
                        "optimizer_steps": 1, "exposure_tokens": 20, "elapsed_seconds": 1}

    def review(self, **change):
        return r.project_telemetry(self.base, {**self.current, **change}, a.MAX_BUDGET, now=101)

    def test_projection_is_bounded(self):
        result = self.review()
        self.assertEqual(result["status"], "TELEMETRY_REVIEW_PASS")
        self.assertEqual(result["telemetry"]["optimizer_steps"], 1)
        self.assertNotIn("run_id", result["telemetry"])
        self.assertFalse(result["execution_authorized"])
        self.assertFalse(result["stop_review_required"])

    def test_budget_reach_advises_review_only(self):
        for change in ({"optimizer_steps": 5}, {"exposure_tokens": 100}, {"elapsed_seconds": 60}):
            result = self.review(**change)
            self.assertTrue(result["stop_review_required"])
            self.assertFalse(result["stop_dispatched"])

    def test_reject_bad_counter_and_order(self):
        for change in ({"sequence": 0}, {"sequence": 2}, {"observed_at": 102},
                       {"observed_at": 70}, {"optimizer_steps": -1},
                       {"elapsed_seconds": True}, {"gpu_used_mib": 8193},
                       {"gpu_total_mib": 4096}):
            result = self.review(**change)
            self.assertEqual(result["status"], "DENIED")
            self.assertTrue(result["stop_review_required"])
            self.assertFalse(result["stop_dispatched"])

    def test_reject_foreign_scope_payload_and_invalid_transition(self):
        for change in ({"scope": "LIVE"}, {"run_id": "V87"}, {"message": "raw log"},
                       {"state": "FINISHED", "stop_category": "COMPLETED"},
                       {"stop_category": "BUDGET"}):
            self.assertEqual(self.review(**change)["status"], "DENIED")

    def test_terminal_state_cannot_resume_and_counters_cannot_regress(self):
        prev = {**self.current, "state": "FINISHED", "stop_category": "COMPLETED"}
        next_sample = {**self.current, "sequence": 2, "observed_at": 102}
        self.assertEqual(r.project_telemetry(prev, next_sample, a.MAX_BUDGET, now=102)["status"], "DENIED")
        self.assertEqual(r.project_telemetry(self.current, {**next_sample, "optimizer_steps": 0},
                                             a.MAX_BUDGET, now=102)["status"], "DENIED")


class ReportTests(unittest.TestCase):
    def test_report_contains_no_execution_authority(self):
        ci = {**dict.fromkeys(g.CI_FLAGS, 1), "CI_RUN_ID": 1, "CI_RUN_ATTEMPT": 1,
              "CI_EVENT_CODE": 1, "CI_PYTHON_MAJOR": 3, "CI_PYTHON_MINOR": 12,
              "CI_PYTHON_PATCH": 3, "CI_PACKAGE_INSTALL_STARTED": 0}
        report = g.build_ci_report("a"*40, {k: "b"*64 for k in g.RESOURCE_TELEMETRY_INPUTS},
                                   1, 0, ci, g.STEP_04, audit.EXPECTED)
        g.validate_report(report)
        for key in ("TRAINING_AUTHORIZED", "TRAINING_STARTED", "V87_STARTED", "LIVE_LOCK_ACQUIRED",
                    "GPU_RESERVATION_CREATED", "STOP_DISPATCHED", "LIVE_TELEMETRY_COLLECTED"):
            self.assertEqual(report["metrics"][key], 0)
        self.assertEqual(report["next_action"], g.NEXT_04)
        with self.assertRaises(ValueError):
            audit.validate({**audit.EXPECTED, "LIVE_LOCK_ACQUIRED": 1})
