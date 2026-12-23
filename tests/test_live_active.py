import json
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.live_active import collect_active


class LiveActiveTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.run = Path(self.temp.name)
        self.now = int(time.time())

        self.process = {
            "identity_verified": True,
            "state": "PROCESS_MATCH",
            "pid": 1234,
            "start_ticks": 0,
        }

        self.manifest = {
            "schema_version": "v62-margin-run-1",
            "status": "RUNNING",
            "started_unix": self.now,
            "run_dir": str(self.run),
            "blind_test_during_training": False,
            "max_optimizer_steps": 100,
            "max_exposure_tokens": 10000,
        }

        self.write_manifest()
        (self.run / ".training.lock").write_text("1234")
        (self.run / "metrics.jsonl").write_text(
            json.dumps({
                "type": "validation",
                "step": 0,
                "exposure_tokens": 0,
                "validation_loss": 1.5,
            }) + chr(10)
        )

    def write_manifest(self):
        (self.run / "RUN-MANIFEST.json").write_text(
            json.dumps(self.manifest)
        )

    def collect(self, source_ok=True, observed=None):
        with patch(
            "tools.live_active.boot_time",
            return_value=self.now,
        ), patch(
            "tools.live_active.inspect_process",
            return_value=(
                self.process if observed is None else observed
            ),
        ):
            return collect_active(
                self.run,
                self.process,
                lambda: source_ok,
            )

    def test_synthetic_observation(self):
        result = self.collect()
        self.assertIsNotNone(result)
        self.assertEqual(result["state"], "RUNNING_OBSERVED")

    def test_wrong_pid(self):
        (self.run / ".training.lock").write_text("5678")
        self.assertIsNone(self.collect())

    def test_wrong_run(self):
        self.manifest["run_dir"] = "/tmp/other"
        self.write_manifest()
        self.assertIsNone(self.collect())

    def test_blind_scope_denied(self):
        self.manifest["blind_test_during_training"] = True
        self.write_manifest()
        self.assertIsNone(self.collect())

    def test_source_mismatch(self):
        self.assertIsNone(self.collect(source_ok=False))

    def test_process_changed(self):
        changed = dict(self.process, start_ticks=123)
        self.assertIsNone(self.collect(observed=changed))

    def test_missing_metrics(self):
        (self.run / "metrics.jsonl").unlink()
        self.assertIsNone(self.collect())

    def test_symlink_denied(self):
        path = self.run / "metrics.jsonl"
        path.unlink()
        path.symlink_to(self.run / "RUN-MANIFEST.json")
        self.assertIsNone(self.collect())
