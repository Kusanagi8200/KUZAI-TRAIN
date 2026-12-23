"""Publish bounded FHC2 sync receipts separately from technical GOGIT reports."""
import argparse
import fcntl
import hashlib
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from tools import gogit as g, final_audit

REPORTS = "reports/sync"
PUBLISHER = "tools/gogit_sync.py"
METRICS = {"LOCAL_REMOTE_SYNC_PREPUBLICATION": 1, "BACKUP_INTEGRITY": 1,
           "TRAINING_STARTED": 0, "V87_STARTED": 0}


def build_receipt(source, technical_step, technical_digest, publisher_digest):
    g.require(type(source) is str and g.HEX40.fullmatch(source), "INVALID_SOURCE_COMMIT")
    g.require(technical_step in g.NEXT_ACTIONS, "INVALID_TECHNICAL_STEP")
    g.require(all(type(v) is str and g.HEX64.fullmatch(v)
                  for v in (technical_digest, publisher_digest)), "INVALID_RECEIPT_HASH")
    return {"schema_version": 1, "project": "KUZAI-TRAIN",
            "step_id": "KUZAI-TRAIN-SYNC-" + source.upper(),
            "source_commit": source, "technical_step_id": technical_step,
            "technical_report_sha256": technical_digest, "publisher_sha256": publisher_digest,
            "metrics": dict(METRICS)}


def validate_receipt(receipt):
    g.require(type(receipt) is dict, "INVALID_RECEIPT")
    expected = build_receipt(receipt["source_commit"], receipt["technical_step_id"],
                             receipt["technical_report_sha256"], receipt["publisher_sha256"])
    g.require(type(receipt["schema_version"]) is int and receipt == expected
              and all(type(v) is int for v in receipt["metrics"].values()), "INVALID_RECEIPT")
    return expected


def render(receipt):
    validate_receipt(receipt)
    return ("\n".join([g.MARKER, "STEP_ID=" + receipt["step_id"],
                       "SOURCE_COMMIT=" + receipt["source_commit"],
                       "TECHNICAL_STEP_ID=" + receipt["technical_step_id"],
                       "TECHNICAL_REPORT_SHA256=" + receipt["technical_report_sha256"],
                       "PUBLISHER_SHA256=" + receipt["publisher_sha256"],
                       "SYNC_STATUS=PASS", "REMOTE_SYNC_PREPUBLICATION=PASS",
                       "BACKUP_INTEGRITY=PASS", "TRAINING_STARTED=0", "V87_STARTED=0"]) + "\n").encode()


def receipt_paths(root, receipt):
    folder = root / REPORTS
    hist = folder / "history"
    step = receipt["step_id"]
    return (hist / (step + ".json"), hist / (step + ".txt"),
            folder / "latest.json", folder / "latest.txt")


def store(root, receipt, backup_root):
    validate_receipt(receipt)
    paths = receipt_paths(root, receipt)
    for path in paths:
        g.ensure_path(path)
    g.require(not paths[0].exists() and not paths[1].exists(), "HISTORY_ALREADY_EXISTS")
    paths[0].parent.mkdir(parents=True, exist_ok=True)
    g.backup_latest(paths[2:], paths[0].parent, backup_root)
    data = (g.serialize(receipt), render(receipt))
    for path, content in zip(paths[:2], data):
        g.exclusive_write(path, content)
    for path, content in zip(paths[2:], data):
        g.replace_atomic(path, content)
    g.require(all(g.read_safe(p) == c for p, c in zip(paths, data + data)),
              "RECEIPT_INTEGRITY_FAILED")
    return sorted(str(p.relative_to(root)) for p in paths)


def file_digest(path):
    digest = hashlib.sha256()
    g.ensure_path(path)
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def backup_repository(root, source):
    g.ensure_path(g.BACKUPS)
    g.BACKUPS.mkdir(parents=True, exist_ok=True, mode=0o700)
    folder = Path(tempfile.mkdtemp(prefix=g.timestamp() + "-sync-", dir=g.BACKUPS))
    bundle = folder / "repo.bundle"
    g.git(root, "bundle", "create", str(bundle), "--all")
    g.git(root, "bundle", "verify", str(bundle))
    g.require(source + " refs/heads/main" in g.git(root, "bundle", "list-heads", str(bundle)).splitlines(),
              "BACKUP_SOURCE_MISSING")
    digest = file_digest(bundle)
    manifest = (digest + "  repo.bundle\n").encode()
    g.exclusive_write(folder / "SHA256SUMS", manifest)
    g.require(file_digest(bundle) == digest and g.read_safe(folder / "SHA256SUMS") == manifest,
              "BACKUP_INTEGRITY_FAILED")
    return folder


def current_technical(root, source):
    raw = g.read_safe(root / "reports/assistant-results/latest.json")
    report = json.loads(raw)
    g.require(g.previous_step(root, report["step_id"]) == report, "TECHNICAL_REPORT_NOT_ACCEPTED")
    final_audit.verify_source(root, report, source)
    return report["step_id"], g.sha256(raw)


def publish(root, expected):
    g.require_fhc2()
    g.ensure_path(root)
    g.require(root == g.FHC2_ROOT, "WRONG_CHECKOUT_PATH")
    g.require(type(expected) is str and g.HEX40.fullmatch(expected), "INVALID_SOURCE_COMMIT")
    g.require(g.synchronized(root) == expected, "EXPECTED_SYNC_SOURCE_MISMATCH")
    git_dir = Path(g.git(root, "rev-parse", "--absolute-git-dir"))
    g.ensure_path(git_dir)
    g.require(git_dir == root / ".git", "UNSUPPORTED_GIT_LAYOUT")
    lock = git_dir / "gogit.lock"
    g.ensure_path(lock)
    with lock.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        g.require(g.synchronized(root) == expected, "SOURCE_CHANGED")
        step, digest = current_technical(root, expected)
        path = root / PUBLISHER
        g.require(g.git(root, "hash-object", "--no-filters", "--", PUBLISHER)
                  == g.git(root, "rev-parse", "HEAD:" + PUBLISHER), "PUBLISHER_NOT_COMMITTED")
        receipt = build_receipt(expected, step, digest, g.sha256(g.read_safe(path)))
        g.require(not any(p.exists() for p in receipt_paths(root, receipt)[:2]),
                  "HISTORY_ALREADY_EXISTS")
        backup = backup_repository(root, expected)
        g.require(g.synchronized(root) == expected, "SOURCE_CHANGED")
        paths = store(root, receipt, backup)
        g.git(root, "add", "--", *paths)
        g.require(sorted(g.git(root, "diff", "--cached", "--name-only").splitlines()) == paths,
                  "UNEXPECTED_STAGED_CONTENT")
        g.git(root, "diff", "--cached", "--check")
        g.require(not g.git(root, "diff", "--name-only") and
                  not g.git(root, "ls-files", "--others", "--exclude-standard"), "UNEXPECTED_LOCAL_CHANGES")
        g.git(root, "commit", "-m", "gogit sync: " + expected)
        committed = g.clean_repo(root)
        g.require(g.git(root, "rev-parse", "HEAD^") == expected and
                  sorted(g.git(root, "diff-tree", "--no-commit-id", "--name-only", "-r",
                               committed).splitlines()) == paths, "UNEXPECTED_RECEIPT_COMMIT")
        g.require(g.git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main")
                  == expected + "\trefs/heads/main", "REMOTE_MOVED_BEFORE_PUSH")
        g.git(root, "push", "origin", "HEAD:refs/heads/main")
        g.require(g.synchronized(root) == committed, "POST_PUSH_VERIFICATION_FAILED")
        return receipt, committed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--expected", required=True, help="exact already-synchronized main commit")
    parser.add_argument("--publish", action="store_true", required=True)
    args = parser.parse_args()
    try:
        receipt, commit = publish(ROOT, args.expected)
        print(render(receipt).decode(), end="")
        print("PUBLICATION_STATUS=PASS\nREMOTE_SYNC=PASS\nRECEIPT_COMMIT=" + commit)
        return 0
    except Exception as error:
        print(g.MARKER)
        code = str(error) if isinstance(error, g.GogitError) else "UNEXPECTED_FAILURE"
        print("SYNC_RECEIPT_STATUS=FAIL\nERROR_CODE=" + code)
        return 1


if __name__ == "__main__":
    sys.exit(main())
