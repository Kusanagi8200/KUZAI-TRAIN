import fcntl
import os
import tempfile
import time
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.live_export import atomic_write, envelope, export_once
from tools.live_guard import guarded_export, read_fresh_snapshot


class LiveGuardTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.path = self.directory / "snapshot.json"

    @patch("tools.live_guard.export_once", return_value={"ok": True})
    def test_guarded_export(self, export):
        self.assertEqual(
            guarded_export("/tmp/run", self.directory),
            {"ok": True},
        )
        export.assert_called_once()

    @patch("tools.live_guard.export_once")
    def test_concurrent_export_denied(self, export):
        fd = os.open(
            self.directory / ".export.lock",
            os.O_CREAT | os.O_RDWR,
            0o600,
        )

        try:
            fcntl.flock(fd, fcntl.LOCK_EX | fcntl.LOCK_NB)

            with self.assertRaises(BlockingIOError):
                guarded_export("/tmp/run", self.directory)

            export.assert_not_called()

        finally:
            os.close(fd)

    def test_symlink_lock_denied(self):
        target = self.directory / "target"
        target.write_text("unchanged")
        (self.directory / ".export.lock").symlink_to(target)

        with self.assertRaises(OSError):
            guarded_export("/tmp/run", self.directory)

        self.assertEqual(target.read_text(), "unchanged")

    def test_unsafe_directory(self):
        self.directory.chmod(0o777)

        with self.assertRaises(ValueError):
            guarded_export("/tmp/run", self.directory)

    def test_missing_snapshot(self):
        self.assertIsNone(read_fresh_snapshot(self.path))

    @patch("tools.live_guard.read_previous")
    def test_stale_snapshot(self, read):
        self.path.touch()
        read.return_value = {
            "schema_version": 1,
            "generated_unix": 900,
            "training_authority": False,
            "observation": {},
            "rates": {},
        }
        self.assertIsNone(read_fresh_snapshot(self.path, now=1000))

    @patch("tools.live_export.inspect_process")
    @patch("tools.live_export.collect")
    @patch("tools.live_export.time.monotonic")
    def test_successive_active_samples(self, clock, collect, inspect):
        inspect.return_value = {
            "identity_verified": True,
            "state": "PROCESS_MATCH",
            "pid": 1234,
            "start_ticks": 100,
        }

        def observation(step, tokens):
            return {
                "state": "RUNNING_OBSERVED",
                "live": True,
                "run_id": "synthetic",
                "metrics": {
                    "optimizer_steps": step,
                    "exposure_tokens": tokens,
                    "max_optimizer_steps": 100,
                    "max_exposure_tokens": 10000,
                },
            }

        collect.side_effect = [
            observation(10, 1000),
            observation(15, 1500),
        ]

        clock.side_effect = [100, 110]

        first = export_once("/tmp/run", self.directory)
        second = export_once("/tmp/run", self.directory)

        self.assertIsNone(first["rates"]["eta_seconds"])
        self.assertEqual(second["rates"]["tokens_per_second"], 50)
        self.assertEqual(second["rates"]["seconds_per_step"], 2)
        self.assertEqual(second["rates"]["eta_seconds"], 170)
