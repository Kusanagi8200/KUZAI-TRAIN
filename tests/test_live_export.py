import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.live_export import (
    atomic_write,
    envelope,
    read_previous,
    build_sample,
    export_once,
)


class LiveExportTests(unittest.TestCase):

    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.directory = Path(self.temp.name)
        self.path = self.directory / "snapshot.json"

    def test_roundtrip(self):
        data = {"value": 123}
        atomic_write(self.path, envelope(data))
        self.assertEqual(read_previous(self.path), data)

    def test_integrity_failure(self):
        data = envelope({"value": 123})
        data["payload"]["value"] = 456
        atomic_write(self.path, data)
        self.assertIsNone(read_previous(self.path))

    def test_private_permissions(self):
        atomic_write(self.path, envelope({}))
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o600)

    def test_public_permissions(self):
        atomic_write(self.path, envelope({}), 0o644)
        self.assertEqual(self.path.stat().st_mode & 0o777, 0o644)

    def test_replacement(self):
        atomic_write(self.path, envelope({"value": 1}))
        atomic_write(self.path, envelope({"value": 2}))
        self.assertEqual(read_previous(self.path), {"value": 2})
        self.assertEqual(len(list(self.directory.iterdir())), 1)

    def test_symlink_rejected(self):
        target = self.directory / "target"
        target.write_text("unchanged")
        self.path.symlink_to(target)

        with self.assertRaises(ValueError):
            atomic_write(self.path, envelope({}))

        self.assertEqual(target.read_text(), "unchanged")

    def test_invalid_json(self):
        self.path.write_text("invalid")
        self.assertIsNone(read_previous(self.path))

    def test_missing_snapshot(self):
        self.assertIsNone(read_previous(self.path))

    def test_historical_sample_rejected(self):
        self.assertIsNone(build_sample(
            {"state": "HISTORICAL", "live": False},
            {},
            100,
            "boot",
        ))

    @patch("tools.live_export.inspect_process")
    @patch("tools.live_export.collect")
    def test_historical_export(self, collect, inspect):
        collect.return_value = {
            "state": "HISTORICAL",
            "live": False,
            "run_id": "historical",
        }

        inspect.return_value = {
            "identity_verified": False,
            "state": "NO_LOCK",
        }

        data = export_once("/tmp/historical", self.directory)

        self.assertFalse(data["training_authority"])
        self.assertIsNone(data["rates"]["eta_seconds"])
        self.assertEqual(read_previous(self.path), data)
        self.assertIsNone(
            read_previous(self.directory / "previous.json")
        )

    @patch("tools.live_export.inspect_process")
    @patch("tools.live_export.collect")
    def test_changed_process_rejected(self, collect, inspect):
        collect.return_value = {
            "state": "RUNNING_OBSERVED",
            "live": True,
            "metrics": {},
        }

        inspect.side_effect = [
            {"identity_verified": True, "pid": 123},
            {"identity_verified": True, "pid": 456},
        ]

        data = export_once("/tmp/synthetic", self.directory)

        self.assertFalse(data["observation"]["live"])
        self.assertEqual(
            data["observation"]["state"], "UNVERIFIED"
        )
        self.assertIsNone(data["rates"]["eta_seconds"])
