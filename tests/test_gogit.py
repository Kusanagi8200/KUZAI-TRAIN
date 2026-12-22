import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools import gogit as g


class GogitTests(unittest.TestCase):
    def report(self, failed=0):
        return g.build_report("a" * 40, {name: "b" * 64 for name in g.INPUTS},
                              12, failed, "ISOLATED_DEVELOPMENT")

    def test_pass_report(self):
        report = self.report()
        self.assertEqual(report["step_status"], "PASS")
        self.assertEqual(report["next_action"], g.NEXT)
        self.assertEqual(report["metrics"]["TRAINING_STARTED"], 0)
        self.assertEqual(report["metrics"]["BLIND_ACCESS"], 0)

    def test_fail_report(self):
        report = self.report(1)
        self.assertEqual(report["step_status"], "FAIL")
        self.assertEqual(report["next_action"], "REVIEW_GOGIT_SELFTEST_FAILURE")

    def test_serialization_and_marker(self):
        report = self.report()
        self.assertEqual(json.loads(g.serialize(report)), report)
        self.assertEqual(g.serialize(report), g.serialize(report))
        self.assertTrue(g.render(report).startswith((g.MARKER + "\n").encode()))
        self.assertIn(b"STEP_STATUS=PASS\n", g.render(report))

    def test_invalid_source_and_hash(self):
        good = {name: "b" * 64 for name in g.INPUTS}
        for source, hashes in [("invalid", good), ("a" * 40, {}),
                               ("a" * 40, {name: "x" for name in g.INPUTS})]:
            with self.assertRaises(RuntimeError):
                g.build_report(source, hashes, 12, 0, "ISOLATED_DEVELOPMENT")

    def test_invalid_counts_and_scope(self):
        hashes = {name: "b" * 64 for name in g.INPUTS}
        for run, fail, scope in [(0, 0, "LOCAL_REPOSITORY"), (1, 2, "LOCAL_REPOSITORY"),
                                 (True, 0, "LOCAL_REPOSITORY"), (1, 0, "untrusted")]:
            with self.assertRaises(RuntimeError):
                g.build_report("a" * 40, hashes, run, fail, scope)

    def test_storage_and_duplicate_history_rejection(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            report = self.report()
            paths = g.store_report(root, report, root / "backups")
            self.assertEqual(len(paths), 4)
            latest = root / "reports/assistant-results/latest.json"
            self.assertEqual(latest.read_bytes(), g.serialize(report))
            with self.assertRaisesRegex(RuntimeError, "HISTORY_ALREADY_EXISTS"):
                g.store_report(root, report, root / "backups")
            self.assertEqual(latest.read_bytes(), g.serialize(report))

    def test_failed_or_unallowlisted_report_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with self.assertRaisesRegex(RuntimeError, "FAILED_REPORT_NOT_PUBLISHABLE"):
                g.store_report(root, self.report(1), root / "backups")
            bad = self.report()
            bad["metrics"]["RAW_CONTENT"] = "fixture-not-public"
            with self.assertRaisesRegex(RuntimeError, "REPORT_NOT_ALLOWLISTED"):
                g.store_report(root, bad, root / "backups")
            self.assertFalse((root / "reports").exists())

    def test_symlink_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            (root / "outside").mkdir()
            (root / "reports").symlink_to(root / "outside", target_is_directory=True)
            with self.assertRaisesRegex(RuntimeError, "UNSAFE_PATH"):
                g.store_report(root, self.report(), root / "backups")
            self.assertEqual(list((root / "outside").iterdir()), [])

    def previous_pair(self, root):
        history = root / "history"
        history.mkdir()
        old = "KUZAI-TRAIN-00A-FIXTURE-001"
        data = (json.dumps({"step_id": old}).encode(), b"fixture\n")
        latest = (root / "latest.json", root / "latest.txt")
        for path, content in zip(latest, data):
            path.write_bytes(content)
        for suffix, content in zip((".json", ".txt"), data):
            (history / (old + suffix)).write_bytes(content)
        return latest, history, data

    def test_verified_timestamped_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            latest, history, data = self.previous_pair(root)
            folder = g.backup_latest(latest, history, root / "backups")
            self.assertTrue(folder.name[:8].isdigit())
            for path, content in zip(latest, data):
                self.assertEqual(g.sha256((folder / path.name).read_bytes()), g.sha256(content))
            self.assertIn(g.sha256(data[0]), (folder / "SHA256SUMS").read_text())

    def test_incomplete_or_corrupt_latest_stops(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            latest, history, _ = self.previous_pair(root)
            latest[1].write_bytes(b"corrupt")
            with self.assertRaisesRegex(RuntimeError, "LATEST_HISTORY_MISMATCH"):
                g.backup_latest(latest, history, root / "backups")
            latest[1].unlink()
            with self.assertRaisesRegex(RuntimeError, "INCOMPLETE_LATEST_PAIR"):
                g.backup_latest(latest, history, root / "backups")
            self.assertFalse((root / "backups").exists())

    def test_clean_repo_and_wrong_remote(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            def git(*args):
                subprocess.run(["git", *args], cwd=root, check=True, capture_output=True)
            git("init", "--template=", "-b", "main")
            git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid",
                "-c", "commit.gpgsign=false", "-c", "core.hooksPath=/dev/null",
                "commit", "--allow-empty", "-m", "fixture")
            self.assertRegex(g.clean_repo(root), r"^[0-9a-f]{40}$")
            git("remote", "add", "origin", str(root / "not-a-real-remote"))
            with self.assertRaisesRegex(RuntimeError, "WRONG_REMOTE"):
                g.synchronized(root)
            (root / "untracked").write_text("fixture")
            with self.assertRaisesRegex(RuntimeError, "WORKTREE_NOT_CLEAN"):
                g.clean_repo(root)

    def test_publication_requires_root_and_fhc2_before_git(self):
        with patch.object(g.os, "geteuid", return_value=1000), patch.object(g, "synchronized") as sync:
            with self.assertRaisesRegex(RuntimeError, "ROOT_REQUIRED_FOR_PUBLICATION"):
                g.publish(Path("/unused"))
            sync.assert_not_called()
        with patch.object(g.os, "geteuid", return_value=0), \
             patch.object(g.socket, "gethostname", return_value="isolated-dev"), \
             patch.object(g, "synchronized") as sync:
            with self.assertRaisesRegex(RuntimeError, "WRONG_PUBLICATION_HOST"):
                g.publish(Path("/unused"))
            sync.assert_not_called()

    def report_b(self, source="c" * 40, checks=None):
        return g.build_report(source, {name: "b" * 64 for name in g.INPUTS}, 12, 0,
                              "FHC2_LOCAL_INITIALIZATION", g.STEP_B,
                              dict.fromkeys(g.B_CHECKS, 1) if checks is None else checks)

    def test_initialization_report_strict_check_schema(self):
        report = self.report_b()
        self.assertEqual(report["next_action"], g.NEXT_B)
        self.assertEqual(report["step_id"], g.STEP_B)
        g.validate_report(report)
        for invalid in ({}, dict.fromkeys(g.B_CHECKS, 0), dict.fromkeys(g.B_CHECKS, True)):
            with self.assertRaisesRegex(RuntimeError, "INVALID_INITIALIZATION_CHECKS"):
                self.report_b(checks=invalid)

    def test_initialization_preserves_previous_report_and_backup(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            backups = root / "backups"
            a, b = self.report(), self.report_b()
            a_paths = g.store_report(root, a, backups)
            self.assertEqual(g.previous_step(root), a)
            b_paths = g.store_report(root, b, backups)
            self.assertEqual(len(a_paths), len(b_paths))
            reports = root / "reports/assistant-results"
            self.assertEqual((reports / "history" / (g.STEP + ".json")).read_bytes(), g.serialize(a))
            self.assertEqual((reports / "history" / (g.STEP_B + ".json")).read_bytes(), g.serialize(b))
            self.assertEqual((reports / "latest.json").read_bytes(), g.serialize(b))
            snapshots = list(backups.iterdir())
            self.assertEqual(len(snapshots), 1)
            self.assertEqual((snapshots[0] / "latest.json").read_bytes(), g.serialize(a))
            with self.assertRaisesRegex(RuntimeError, "PREVIOUS_STEP_NOT_LATEST"):
                g.previous_step(root)

    def test_initialization_rejects_wrong_checkout_before_network(self):
        with patch.object(g, "require_fhc2"), patch.object(g, "synchronized") as sync:
            with self.assertRaisesRegex(RuntimeError, "WRONG_CHECKOUT_PATH"):
                g.initialization_preflight(Path("/unused"))
            sync.assert_not_called()

    def test_isolated_publication_transaction_to_local_bare_repository(self):
        with tempfile.TemporaryDirectory() as tmp:
            parent = Path(tmp).resolve()
            root, remote, backups = parent / "work", parent / "remote.git", parent / "backups"
            root.mkdir()
            def git(cwd, *args):
                return subprocess.check_output(["git", *args], cwd=cwd, stderr=subprocess.PIPE,
                                               text=True).strip()
            git(parent, "init", "--template=", "--bare", "-b", "main", str(remote))
            git(root, "init", "--template=", "-b", "main")
            git(root, "config", "user.name", "Fixture")
            git(root, "config", "user.email", "fixture@example.invalid")
            git(root, "config", "commit.gpgsign", "false")
            git(root, "config", "core.hooksPath", "/dev/null")
            git(root, "remote", "add", "origin", str(remote))
            git(root, "-c", "commit.gpgsign=false", "commit", "--allow-empty", "-m", "source")
            source_a = git(root, "rev-parse", "HEAD")
            a = g.build_report(source_a, {name: "b" * 64 for name in g.INPUTS}, 12, 0,
                               "ISOLATED_DEVELOPMENT")
            g.store_report(root, a, backups)
            git(root, "add", "reports")
            git(root, "commit", "-m", "previous report")
            git(root, "push", "origin", "main")
            source_b = git(root, "rev-parse", "HEAD")
            b = self.report_b(source_b)
            with patch.object(g, "require_fhc2"), patch.object(g, "FHC2_ROOT", root), \
                 patch.object(g, "REMOTES", {str(remote)}), patch.object(g, "BACKUPS", backups), \
                 patch.object(g, "run_check", return_value=b):
                verified, checks = g.initialization_preflight(root)
                self.assertEqual(verified, source_b)
                self.assertEqual(checks, dict.fromkeys(g.B_CHECKS, 1))
                report, published = g.publish(root, g.STEP_B)
            self.assertEqual(report, b)
            self.assertEqual(git(remote, "rev-parse", "refs/heads/main"), published)
            self.assertEqual(git(root, "status", "--porcelain"), "")
            history = root / "reports/assistant-results/history"
            self.assertEqual((history / (g.STEP + ".json")).read_bytes(), g.serialize(a))
            self.assertEqual((history / (g.STEP_B + ".json")).read_bytes(), g.serialize(b))


if __name__ == "__main__":
    unittest.main()
