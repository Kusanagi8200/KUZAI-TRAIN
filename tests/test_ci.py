from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tools import gogit as g
from tools import gogit_ci as ci


def fixture_env():
    return {"GITHUB_ACTIONS": "true", "RUNNER_ENVIRONMENT": "github-hosted", "RUNNER_OS": "Linux",
            "RUNNER_ARCH": "X64", "GITHUB_REPOSITORY": "Kusanagi8200/KUZAI-TRAIN", "GITHUB_JOB": "cpu_ci",
            "GITHUB_SHA": "a" * 40, "CUDA_VISIBLE_DEVICES": "", "HIP_VISIBLE_DEVICES": "",
            "GITHUB_RUN_ID": "123456", "GITHUB_RUN_ATTEMPT": "1", "GITHUB_EVENT_NAME": "push"}


class CiTests(unittest.TestCase):
    def data(self):
        return ci.environment(fixture_env(), "a" * 40, False, (3, 12, 3))

    def test_hosted_cpu_and_source_gate(self):
        data = self.data()
        self.assertEqual(data["CI_RUN_ID"], 123456)
        self.assertEqual(data["CI_CPU_ONLY_PASS"], 1)
        for key, value in (("RUNNER_ENVIRONMENT", "self-hosted"), ("GITHUB_ACTIONS", "false"),
                           ("GITHUB_REPOSITORY", "other/repo"), ("GITHUB_SHA", "b" * 40),
                           ("CUDA_VISIBLE_DEVICES", "0"), ("GITHUB_RUN_ID", "invalid"),
                           ("GITHUB_EVENT_NAME", "schedule")):
            with self.assertRaises(RuntimeError):
                ci.environment({**fixture_env(), key: value}, "a" * 40, False, (3, 12, 3))
        with self.assertRaisesRegex(RuntimeError, "GPU_VISIBLE"):
            ci.environment(fixture_env(), "a" * 40, True, (3, 12, 3))
        with self.assertRaisesRegex(RuntimeError, "INVALID_PYTHON_VERSION"):
            ci.environment(fixture_env(), "a" * 40, False, (3, 13, 0))

    def test_report_strict_and_training_denied(self):
        hashes = dict.fromkeys(g.E_INPUTS, "b" * 64)
        report = g.build_ci_report("a" * 40, hashes, 35, 0, self.data())
        self.assertEqual(report["next_action"], g.NEXT_E)
        self.assertEqual(report["metrics"]["TRAINING_STARTED"], 0)
        self.assertEqual(report["metrics"]["CI_PACKAGE_INSTALL_STARTED"], 0)
        self.assertEqual(report["producer_sha256"], hashes["tools/gogit_ci.py"])
        g.validate_report(report)
        with self.assertRaises(RuntimeError):
            g.build_ci_report("a" * 40, hashes, 35, 0, {**self.data(), "RAW_CONTENT": "fixture"})
        with self.assertRaises(RuntimeError):
            g.build_ci_report("a" * 40, hashes, 35, 0, {**self.data(), "CI_PACKAGE_INSTALL_STARTED": 1})

    def test_failed_ci_not_publishable(self):
        report = g.build_ci_report("a" * 40, dict.fromkeys(g.E_INPUTS, "b" * 64), 35, 1, self.data())
        self.assertEqual(report["step_status"], "FAIL")
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp).resolve()
            with self.assertRaisesRegex(RuntimeError, "FAILED_REPORT_NOT_PUBLISHABLE"):
                g.store_report(root, report, root / "backups")

    def test_ci_refuses_local_scope_before_tests(self):
        with patch.object(g, "git", side_effect=["/unused", "a" * 40, ""]), \
             patch.dict(ci.os.environ, {}, clear=True), patch.object(g, "selftest") as tests:
            with self.assertRaisesRegex(RuntimeError, "NOT_GITHUB_HOSTED"):
                ci.run(Path("/unused"))
            tests.assert_not_called()


if __name__ == "__main__":
    unittest.main()
