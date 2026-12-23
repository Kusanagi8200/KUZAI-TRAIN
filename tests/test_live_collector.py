import unittest
from unittest.mock import patch

from tools.live_collector import collect
from tools.live_process import DEFAULT_RUN


class LiveCollectorTests(unittest.TestCase):

    @patch("tools.live_collector.verify_sources", return_value=True)
    @patch("tools.live_collector.inspect_process")
    @patch("tools.live_collector.project_history")
    def test_historical(self, history, process, sources):
        process.return_value = {
            "state": "NO_LOCK",
            "identity_verified": False,
        }
        history.return_value = {"historical": True}
        result = collect(DEFAULT_RUN)
        self.assertEqual(result["state"], "HISTORICAL")
        self.assertFalse(result["live"])

    @patch("tools.live_collector.verify_sources", return_value=True)
    @patch("tools.live_collector.inspect_process")
    def test_process_not_certified(self, process, sources):
        process.return_value = {
            "state": "PROCESS_MATCH",
            "identity_verified": True,
        }
        result = collect(DEFAULT_RUN)
        self.assertEqual(result["state"], "UNVERIFIED")
        self.assertFalse(result["live"])

    @patch("tools.live_collector.verify_sources", return_value=False)
    @patch("tools.live_collector.inspect_process")
    def test_unknown(self, process, sources):
        process.return_value = {
            "state": "UNKNOWN",
            "identity_verified": False,
        }
        result = collect(DEFAULT_RUN)
        self.assertEqual(result["state"], "UNKNOWN")
        self.assertFalse(result["live"])

    def test_outside_scope(self):
        with self.assertRaises(ValueError):
            collect("/tmp/other-run")
