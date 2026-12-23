import unittest
from pathlib import Path

from tools.live_process import (
    CLI, DEFAULT_RUN, RUN_ROOT,
    match_command, start_ticks,
)


class LiveProcessTests(unittest.TestCase):

    def match(self, *args, target=DEFAULT_RUN):
        return match_command(
            ["python", str(CLI), *args],
            CLI.parent,
            target,
        )

    def test_default_run(self):
        self.assertTrue(self.match())

    def test_resume(self):
        self.assertTrue(self.match("--resume"))

    def test_explicit_run(self):
        target = RUN_ROOT / "fixture-001"
        self.assertTrue(
            self.match("--run-dir", str(target), target=target)
        )

    def test_verify_only_denied(self):
        self.assertFalse(self.match("--verify-only"))

    def test_unknown_argument_denied(self):
        self.assertFalse(self.match("--unknown"))

    def test_duplicate_resume_denied(self):
        self.assertFalse(self.match("--resume", "--resume"))

    def test_missing_run_dir_denied(self):
        self.assertFalse(self.match("--run-dir"))

    def test_wrong_run_denied(self):
        self.assertFalse(
            self.match("--run-dir", str(RUN_ROOT / "other"))
        )

    def test_wrong_script_denied(self):
        self.assertFalse(
            match_command(
                ["python", "/tmp/other.py"],
                Path("/tmp"),
                DEFAULT_RUN,
            )
        )

    def test_empty_command_denied(self):
        self.assertFalse(
            match_command([], Path("/tmp"), DEFAULT_RUN)
        )

    def test_start_ticks(self):
        fields = ["S"] + ["0"] * 18 + ["12345"]
        self.assertEqual(
            start_ticks("123 (python test) " + " ".join(fields)),
            12345,
        )

    def test_zombie_denied(self):
        fields = ["Z"] + ["0"] * 19
        with self.assertRaises(ValueError):
            start_ticks("123 (python) " + " ".join(fields))


if __name__ == "__main__":
    unittest.main()
