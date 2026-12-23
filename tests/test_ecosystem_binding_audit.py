"""CPU fixtures for immutable upstream binding evidence."""
from pathlib import Path
import unittest
from tools import ecosystem_binding_audit as a
from tools import gogit as g

ROOT = Path(__file__).resolve().parents[1]


class BindingEvidenceTests(unittest.TestCase):
    def test_pinned_public_evidence(self):
        data = a.verify_manifest((ROOT/a.EVIDENCE).read_bytes())
        self.assertEqual(data, a.EXPECTED)
        self.assertEqual(data["AGENTS_CPU_TEST_COUNT"], 182)
        self.assertEqual(data["AGENTS_RUNTIME_DEPLOYED"], 0)

    def test_tampering_and_live_claim_denied(self):
        with self.assertRaises(g.GogitError):
            a.verify_manifest((ROOT/a.EVIDENCE).read_bytes()+b" ")
        for key in ("AGENTS_RUNTIME_DEPLOYED","LIVE_AGENT_CALLED","MONITOR_DEPLOYED","V87_STARTED"):
            with self.assertRaises(ValueError):
                a.validate({**a.EXPECTED,key:1})
