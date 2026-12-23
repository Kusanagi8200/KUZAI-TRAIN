"""CPU-only receipt fixtures, including an isolated bare-Git publication."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch
from tools import gogit as g, gogit_sync as s


class SyncReceiptTests(unittest.TestCase):
    def receipt(self, source="a"*40):
        return s.build_receipt(source, g.STEP, "b"*64, "c"*64)

    def test_strict_receipt_and_scope(self):
        r = self.receipt()
        self.assertEqual(s.validate_receipt(r), r)
        for bad in ({**r, "private": "fixture"}, {**r, "schema_version": True},
                    {**r, "metrics": {**r["metrics"], "V87_STARTED": 1}},
                    {**r, "metrics": {**r["metrics"], "LOCAL_REMOTE_SYNC_PREPUBLICATION": True}}):
            with self.assertRaises((g.GogitError, KeyError, TypeError)):
                s.validate_receipt(bad)
        self.assertIn(b"REMOTE_SYNC_PREPUBLICATION=PASS", s.render(r))

    def test_group_version_and_legacy_compatibility(self):
        old = self.receipt()
        self.assertEqual(old["schema_version"], 1)
        self.assertNotIn(b"AGENTS_SOURCE_COMMIT", s.render(old))
        group = s.build_receipt("a"*40, g.STEP, "b"*64, "c"*64, "d"*40)
        self.assertEqual(s.validate_receipt(group), group)
        self.assertEqual(group["schema_version"], 2)
        self.assertIn(b"AGENTS_REMOTE_SYNC_PREPUBLICATION=PASS", s.render(group))
        with self.assertRaises(g.GogitError):
            s.validate_receipt({**group, "schema_version": 1})
        with self.assertRaises(g.GogitError):
            s.validate_receipt({**group, "metrics": {**group["metrics"], "AGENTS_BACKUP_INTEGRITY": 0}})

    def test_separate_immutable_history(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            first = self.receipt()
            s.store(root, first, root / "backup")
            with self.assertRaisesRegex(g.GogitError, "HISTORY_ALREADY_EXISTS"):
                s.store(root, first, root / "backup")
            second = self.receipt("d"*40)
            s.store(root, second, root / "backup")
            self.assertEqual(json.loads((root / s.REPORTS / "latest.json").read_bytes()), second)
            self.assertEqual((root / s.REPORTS / "history" / (first["step_id"] + ".json")).read_bytes(),
                             g.serialize(first))
            self.assertFalse((root / "reports/assistant-results").exists())
            self.assertTrue(list((root / "backup").glob("*/SHA256SUMS")))

    def test_host_preflight(self):
        with patch.object(g.os, "geteuid", return_value=1000), patch.object(g, "synchronized") as sync:
            with self.assertRaisesRegex(g.GogitError, "ROOT_REQUIRED_FOR_PUBLICATION"):
                s.publish(Path("/unused"), "a"*40)
            sync.assert_not_called()

    def test_local_bare_git_receipt_transaction(self):
        with tempfile.TemporaryDirectory() as tmp:
            base = Path(tmp).resolve()
            root = base / "work"
            remote = base / "remote.git"
            root.mkdir()
            remote.mkdir()
            g.git(root, "init", "--template=", "-b", "main")
            g.git(remote, "init", "--template=", "--bare", "-b", "main")
            for key, value in (("user.name", "Fixture"), ("user.email", "fixture@example.invalid"),
                               ("commit.gpgsign", "false"), ("core.hooksPath", "/dev/null")):
                g.git(root, "config", key, value)
            for name in (*g.INPUTS, s.PUBLISHER):
                path = root / name
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(b"fixture\n")
            g.git(root, "add", ".")
            g.git(root, "commit", "-m", "fixture source")
            source = g.git(root, "rev-parse", "HEAD")
            report = g.build_report(source, {k: g.sha256((root/k).read_bytes()) for k in g.INPUTS},
                                    1, 0, "ISOLATED_DEVELOPMENT")
            g.store_report(root, report, base / "prior-backups")
            g.git(root, "add", "reports")
            g.git(root, "commit", "-m", "fixture technical report")
            expected = g.git(root, "rev-parse", "HEAD")
            g.git(root, "remote", "add", "origin", str(remote))
            g.git(root, "push", "origin", "HEAD:refs/heads/main")
            with patch.object(g, "require_fhc2"), patch.object(g, "FHC2_ROOT", root), \
                 patch.object(g, "REMOTES", {str(remote)}), patch.object(g, "BACKUPS", base/"backups"):
                with self.assertRaisesRegex(g.GogitError, "EXPECTED_SYNC_SOURCE_MISMATCH"):
                    s.publish(root, "e"*40)
                receipt, commit = s.publish(root, expected)
                self.assertEqual(g.synchronized(root), commit)
                self.assertEqual(receipt["source_commit"], expected)
                self.assertEqual(g.previous_step(root), report)
                self.assertEqual(len(g.git(root, "diff-tree", "--no-commit-id", "--name-only", "-r",
                                           commit).splitlines()), 4)
                self.assertTrue(list((base/"backups").glob("*/repo.bundle")))
                agents = base/"agents"
                agents_remote = base/"agents.git"
                agents.mkdir(); agents_remote.mkdir()
                g.git(agents, "init", "--template=", "-b", "main")
                g.git(agents_remote, "init", "--template=", "--bare", "-b", "main")
                for key, value in (("user.name", "Fixture"), ("user.email", "fixture@example.invalid"),
                                   ("commit.gpgsign", "false"), ("core.hooksPath", "/dev/null")):
                    g.git(agents, "config", key, value)
                g.git(agents, "commit", "--allow-empty", "-m", "fixture agents")
                agents_source = g.git(agents, "rev-parse", "HEAD")
                g.git(agents, "remote", "add", "origin", str(agents_remote))
                g.git(agents, "push", "origin", "HEAD:refs/heads/main")
                with patch.object(s, "AGENTS_ROOT", agents), patch.object(s, "AGENTS_REMOTES", {str(agents_remote)}), \
                     patch.object(s, "AGENTS_BACKUPS", base/"agents-backups"):
                    with self.assertRaisesRegex(g.GogitError, "EXPECTED_AGENTS_SOURCE_MISMATCH"):
                        s.publish(root, commit, "e"*40)
                    group, group_commit = s.publish(root, commit, agents_source)
                    self.assertEqual(group["agents_source_commit"], agents_source)
                    self.assertEqual(group["schema_version"], 2)
                    self.assertEqual(g.synchronized(root), group_commit)
                    self.assertEqual(s.agents_synchronized(agents_source), agents_source)
                    self.assertTrue(list((base/"agents-backups").glob("*/repo.bundle")))
                    self.assertEqual(g.previous_step(root), report)
