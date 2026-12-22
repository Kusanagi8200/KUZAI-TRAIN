"""KUZAI-TRAIN bounded technical GOGIT interface (standard library only)."""

import argparse
import datetime as dt
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
STEP = "KUZAI-TRAIN-01A-GOGIT-BOOTSTRAP-001"
MARKER = "##### SECTION RESULTS FOR ASSISTANT ######"
NEXT = "KUZAI-TRAIN-01B-LOCAL-INITIALIZATION"
INPUTS = ("tools/gogit.py", "tests/test_gogit.py")
REMOTES = {
    "https://github.com/Kusanagi8200/KUZAI-TRAIN.git",
    "git@github.com:Kusanagi8200/KUZAI-TRAIN.git",
    "ssh://git@github.com/Kusanagi8200/KUZAI-TRAIN.git",
}
BACKUPS = Path("/root/KUZAI-TRAIN-backups/gogit")
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
STEP_NAME = re.compile(r"KUZAI-TRAIN-[0-9A-Z-]{1,90}")


def require(condition, code):
    if not condition:
        raise RuntimeError(code)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def timestamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def git(root, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    result = subprocess.run(["git", *args], cwd=root, env=env,
                            capture_output=True, text=True, timeout=60)
    require(result.returncode == 0, "GIT_COMMAND_FAILED")
    return result.stdout.strip()


def ensure_path(path):
    require(path.is_absolute() and path.resolve() == path,
            "UNSAFE_PATH")


def clean_repo(root):
    require(git(root, "rev-parse", "--show-toplevel") == str(root), "WRONG_REPOSITORY")
    require(git(root, "branch", "--show-current") == "main", "WRONG_BRANCH")
    require(not git(root, "status", "--porcelain"), "WORKTREE_NOT_CLEAN")
    source = git(root, "rev-parse", "HEAD")
    require(HEX40.fullmatch(source), "INVALID_SOURCE_COMMIT")
    return source


def synchronized(root):
    source = clean_repo(root)
    require(git(root, "remote", "get-url", "--all", "origin") in REMOTES,
            "WRONG_REMOTE")
    require(git(root, "remote", "get-url", "--push", "--all", "origin") in REMOTES,
            "WRONG_PUSH_REMOTE")
    require(git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main")
            == source + "\trefs/heads/main", "REMOTE_NOT_SYNCHRONIZED")
    return source


def input_hashes(root):
    hashes = {}
    for name in INPUTS:
        path = root / name
        ensure_path(path)
        require(path.is_file(), "MISSING_AUDIT_INPUT")
        git(root, "ls-files", "--error-unmatch", "--", name)
        require(git(root, "hash-object", "--no-filters", "--", name) ==
                git(root, "rev-parse", "HEAD:" + name), "AUDIT_INPUT_NOT_COMMITTED")
        hashes[name] = sha256(path.read_bytes())
    return hashes


def build_report(source, hashes, tests_run, tests_failed, execution_scope):
    require(isinstance(source, str) and HEX40.fullmatch(source), "INVALID_SOURCE_COMMIT")
    require(set(hashes) == set(INPUTS) and all(isinstance(v, str) and HEX64.fullmatch(v)
            for v in hashes.values()), "INVALID_INPUT_HASHES")
    require(type(tests_run) is int and type(tests_failed) is int and
            1 <= tests_run <= 1000 and 0 <= tests_failed <= tests_run, "INVALID_TEST_COUNTS")
    require(execution_scope in ("ISOLATED_DEVELOPMENT", "LOCAL_REPOSITORY"), "INVALID_SCOPE")
    passed = tests_failed == 0
    return {
        "schema_version": 1,
        "project": "KUZAI-TRAIN",
        "step_id": STEP,
        "step_status": "PASS" if passed else "FAIL",
        "next_action": NEXT if passed else "REVIEW_GOGIT_SELFTEST_FAILURE",
        "source_commit": source,
        "producer_sha256": hashes[INPUTS[0]],
        "input_sha256": hashes,
        "execution_scope": execution_scope,
        "metrics": {"SELFTEST_RUN": tests_run, "SELFTEST_FAIL": tests_failed,
                    "SELFTEST_PASS": int(passed), "TRAINING_AUTHORIZED": 0,
                    "TRAINING_STARTED": 0, "BLIND_ACCESS": 0,
                    "MODEL_DOWNLOAD_STARTED": 0, "SERVICE_RESTARTED": 0},
    }


def serialize(report):
    return (json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode()


def render(report):
    lines = [MARKER, "STEP_ID=" + report["step_id"], "STEP_STATUS=" + report["step_status"],
             "SOURCE_COMMIT=" + report["source_commit"], "EXECUTION_SCOPE=" + report["execution_scope"]]
    lines += [f"{name}={value}" for name, value in sorted(report["metrics"].items())]
    lines.append("NEXT_ACTION=" + report["next_action"])
    return ("\n".join(lines) + "\n").encode()


def read_safe(path):
    ensure_path(path)
    require(path.is_file(), "EXPECTED_FILE_MISSING")
    return path.read_bytes()


def exclusive_write(path, data):
    ensure_path(path)
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def replace_atomic(path, data):
    ensure_path(path)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp, 0o644)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def backup_latest(latest, history, backup_root):
    ensure_path(backup_root)
    for path in latest:
        ensure_path(path)
    present = [path.exists() for path in latest]
    require(all(present) or not any(present), "INCOMPLETE_LATEST_PAIR")
    if not any(present):
        return None
    data = [read_safe(path) for path in latest]
    prior = json.loads(data[0])
    step = prior["step_id"]
    require(isinstance(step, str) and STEP_NAME.fullmatch(step), "INVALID_HISTORY_STEP")
    for path, content in zip((history / (step + ".json"), history / (step + ".txt")), data):
        require(read_safe(path) == content, "LATEST_HISTORY_MISMATCH")
    backup_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    folder = Path(tempfile.mkdtemp(prefix=timestamp() + "-", dir=backup_root))
    for path, content in zip(latest, data):
        exclusive_write(folder / path.name, content)
    manifest = "".join(f"{sha256(content)}  {path.name}\n" for path, content in zip(latest, data)).encode()
    exclusive_write(folder / "SHA256SUMS", manifest)
    for path, content in zip(latest, data):
        require(sha256(read_safe(folder / path.name)) == sha256(content), "BACKUP_INTEGRITY_FAILED")
    require(read_safe(folder / "SHA256SUMS") == manifest, "BACKUP_MANIFEST_FAILED")
    return folder


def store_report(root, report, backup_root):
    require(report == build_report(report["source_commit"], report["input_sha256"],
            report["metrics"]["SELFTEST_RUN"], report["metrics"]["SELFTEST_FAIL"],
            report["execution_scope"]), "REPORT_NOT_ALLOWLISTED")
    require(report["step_status"] == "PASS", "FAILED_REPORT_NOT_PUBLISHABLE")
    reports = root / "reports" / "assistant-results"
    history = reports / "history"
    ensure_path(history)
    history.mkdir(parents=True, exist_ok=True)
    paths = (history / (STEP + ".json"), history / (STEP + ".txt"),
             reports / "latest.json", reports / "latest.txt")
    for path in paths:
        ensure_path(path)
    require(not paths[0].exists() and not paths[1].exists(), "HISTORY_ALREADY_EXISTS")
    backup_latest(paths[2:], history, backup_root)
    data = (serialize(report), render(report))
    for path, content in zip(paths[:2], data):
        exclusive_write(path, content)
    for path, content in zip(paths[2:], data):
        replace_atomic(path, content)
    for path, content in zip(paths, data + data):
        require(read_safe(path) == content, "REPORT_INTEGRITY_FAILED")
    return sorted(str(path.relative_to(root)) for path in paths)


def selftest(root):
    hashes = input_hashes(root)
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_gogit.py")
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    require(result.testsRun > 0 and not result.skipped and not result.expectedFailures
            and not result.unexpectedSuccesses, "INVALID_SELFTEST_RESULT")
    require(input_hashes(root) == hashes, "AUDIT_INPUT_CHANGED")
    return hashes, result.testsRun, len(result.failures) + len(result.errors)


def run_check(root):
    source = clean_repo(root)
    hashes, count, failed = selftest(root)
    require(clean_repo(root) == source, "SOURCE_CHANGED")
    return build_report(source, hashes, count, failed, "LOCAL_REPOSITORY")


def publish(root):
    require(os.geteuid() == 0, "ROOT_REQUIRED_FOR_PUBLICATION")
    require(socket.gethostname().split(".", 1)[0] == "fhc2", "WRONG_PUBLICATION_HOST")
    source = synchronized(root)
    git_dir = Path(git(root, "rev-parse", "--absolute-git-dir"))
    ensure_path(git_dir)
    require(git_dir == root / ".git", "UNSUPPORTED_GIT_LAYOUT")
    lock = git_dir / "gogit.lock"
    ensure_path(lock)
    with lock.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(synchronized(root) == source, "SOURCE_CHANGED")
        report = run_check(root)
        require(report["source_commit"] == source, "SOURCE_CHANGED")
        require(synchronized(root) == source, "SOURCE_CHANGED")
        paths = store_report(root, report, BACKUPS)
        git(root, "add", "--", *paths)
        require(sorted(git(root, "diff", "--cached", "--name-only").splitlines()) == paths,
                "UNEXPECTED_STAGED_CONTENT")
        git(root, "diff", "--cached", "--check")
        require(not git(root, "diff", "--name-only") and
                not git(root, "ls-files", "--others", "--exclude-standard"), "UNEXPECTED_LOCAL_CHANGES")
        git(root, "commit", "-m", "gogit: " + STEP)
        committed = clean_repo(root)
        require(git(root, "rev-parse", "HEAD^") == source, "UNEXPECTED_COMMIT_PARENT")
        require(git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main")
                == source + "\trefs/heads/main", "REMOTE_MOVED_BEFORE_PUSH")
        git(root, "push", "origin", "HEAD:refs/heads/main")
        require(synchronized(root) == committed, "POST_PUSH_VERIFICATION_FAILED")
        return report, committed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", choices=[STEP], required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="read-only technical self-test")
    mode.add_argument("--publish", action="store_true", help="explicitly authorized Git publication")
    args = parser.parse_args()
    try:
        if args.publish:
            report, commit = publish(ROOT)
            print(render(report).decode(), end="")
            print("PUBLICATION_STATUS=PASS\nREMOTE_SYNC=PASS\nWORKTREE=CLEAN\nCOMMIT=" + commit)
        else:
            report = run_check(ROOT)
            print(render(report).decode(), end="")
        return 0 if report["step_status"] == "PASS" else 1
    except Exception:
        # Never publish raw exception strings, credentials, command output or paths.
        print(MARKER)
        print("STEP_ID=" + STEP + "\nSTEP_STATUS=FAIL\nNEXT_ACTION=REVIEW_LOCAL_FAILURE")
        return 1


if __name__ == "__main__":
    sys.exit(main())
