import json
import unittest

from tools.live_projection import project_active, temporal_match


class LiveProjectionTests(unittest.TestCase):

    def project(self, **changes):
        manifest = {
            "schema_version": "v62-margin-run-1",
            "status": "RUNNING",
            "started_unix": 1002,
            "max_optimizer_steps": 100,
            "max_exposure_tokens": 10000,
        }

        event = {
            "type": "train_step",
            "step": 25,
            "exposure_tokens": 2000,
            "step_exposure_tokens": 80,
            "predicted_tokens": 80,
            "train_loss": 1.5,
            "learning_rate": 0.0001,
            "preclip_gradient_norm": 0.5,
        }

        args = {
            "manifest": manifest,
            "raw_metrics": json.dumps(event).encode() + b"\n",
            "process_verified": True,
            "source_verified": True,
            "lock_present": True,
            "process_started": 1000,
            "lock_modified": 1001,
            "metrics_modified": 1095,
            "now": 1100,
        }

        args.update(changes)
        return project_active(**args)

    def test_running(self):
        d = self.project()
        self.assertEqual(d["state"], "RUNNING_OBSERVED")
        self.assertTrue(d["live"])
        self.assertEqual(d["optimizer_steps"], 25)

    def test_progress(self):
        d = self.project()
        self.assertEqual(d["step_budget_percent"], 25)
        self.assertEqual(d["token_budget_percent"], 20)

    def test_no_invented_rates(self):
        d = self.project()
        self.assertIsNone(d["tokens_per_second"])
        self.assertIsNone(d["eta_seconds"])

    def test_stale_metrics(self):
        d = self.project(metrics_modified=1050)
        self.assertFalse(d["live"])
        self.assertIsNone(d["last_training"])

    def test_future_metrics(self):
        self.assertFalse(
            self.project(metrics_modified=1101)["live"]
        )

    def test_recycled_pid(self):
        self.assertFalse(
            self.project(process_started=1050)["live"]
        )

    def test_source_mismatch(self):
        self.assertFalse(
            self.project(source_verified=False)["live"]
        )

    def test_missing_lock(self):
        self.assertFalse(
            self.project(lock_present=False)["live"]
        )

    def test_unverified_process(self):
        self.assertFalse(
            self.project(process_verified=False)["live"]
        )

    def test_empty_metrics(self):
        self.assertFalse(
            self.project(raw_metrics=b"")["live"]
        )

    def test_invalid_temporal_value(self):
        self.assertFalse(
            temporal_match(float("nan"), 1002, 1001, 1100)
        )
