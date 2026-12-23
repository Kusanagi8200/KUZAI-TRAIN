import unittest

from tools.live_state import correlate


class LiveStateTests(unittest.TestCase):

    def state(self, **changes):
        values = {
            "manifest_state": "RUNNING",
            "process_verified": True,
            "lock_present": True,
            "source_verified": True,
            "temporal_verified": True,
            "metrics_fresh": True,
        }
        values.update(changes)
        return correlate(**values)

    def test_running(self):
        self.assertEqual(self.state(), "RUNNING_OBSERVED")

    def test_historical(self):
        self.assertEqual(
            self.state(manifest_state="STOPPED",
                       lock_present=False),
            "HISTORICAL",
        )

    def test_unknown_manifest(self):
        self.assertEqual(
            self.state(manifest_state=None), "UNKNOWN"
        )

    def test_stopped_with_lock(self):
        self.assertEqual(
            self.state(manifest_state="STOPPED"), "UNKNOWN"
        )

    def test_missing_identity(self):
        self.assertEqual(
            self.state(process_verified=False), "UNVERIFIED"
        )

    def test_missing_lock(self):
        self.assertEqual(
            self.state(lock_present=False), "UNVERIFIED"
        )

    def test_source_mismatch(self):
        self.assertEqual(
            self.state(source_verified=False), "UNVERIFIED"
        )

    def test_temporal_mismatch(self):
        self.assertEqual(
            self.state(temporal_verified=False), "UNVERIFIED"
        )

    def test_stale_metrics(self):
        self.assertEqual(
            self.state(metrics_fresh=False),
            "PROCESS_VERIFIED_METRICS_UNCONFIRMED",
        )

    def test_unknown_metrics(self):
        self.assertEqual(
            self.state(metrics_fresh=None),
            "PROCESS_VERIFIED_METRICS_UNCONFIRMED",
        )

    def test_nonboolean_identity(self):
        self.assertEqual(
            self.state(process_verified=1), "UNVERIFIED"
        )
