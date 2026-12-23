"""Read-only process identity checks for native training."""
import os
from pathlib import Path

from tools.live_training import read_bounded

PYTHON_EXE = Path("/usr/bin/python3.12")
CLI = Path(
    "/root/GitHub-Mini-Kuzai/Mini-Kuzai/tools/train_v62_margin.py"
)
RUN_ROOT = Path("/root/Mini-Kuzai/runs")
DEFAULT_RUN = RUN_ROOT / "v62-margin-001"


def start_ticks(raw):
    fields = raw.rsplit(")", 1)[1].split()
    if fields[0] in ("Z", "X", "x"):
        raise ValueError("Inactive process")
    return int(fields[19])


def match_command(argv, cwd, run_dir):
    if len(argv) < 2:
        return False

    script = (cwd / argv[1]).resolve()
    if script != CLI:
        return False

    args = argv[2:]
    target = DEFAULT_RUN
    seen = set()

    while args:
        arg = args.pop(0)
        if arg in seen:
            return False
        seen.add(arg)

        if arg == "--resume":
            continue

        if arg == "--run-dir" and args:
            target = (cwd / args.pop(0)).resolve()
            continue

        return False

    return target == run_dir


def inspect_process(run_dir):
    result = {
        "identity_verified": False,
        "state": "UNKNOWN",
        "pid": None,
        "start_ticks": None,
    }

    try:
        run = Path(run_dir)

        if run.parent != RUN_ROOT or run.resolve() != run:
            return result

        lock = run / ".training.lock"

        if not os.path.lexists(lock):
            result["state"] = "NO_LOCK"
            return result

        raw = read_bounded(lock).strip()

        if not raw.isdigit() or len(raw) > 10:
            return result

        pid = int(raw)

        if pid <= 1:
            return result

        proc = Path("/proc") / str(pid)
        first = start_ticks((proc / "stat").read_text())

        if proc.stat().st_uid != 0:
            return result

        if (proc / "exe").resolve(strict=True) != PYTHON_EXE:
            return result

        cwd = (proc / "cwd").resolve(strict=True)
        argv = (proc / "cmdline").read_bytes()
        argv = argv.rstrip(b"\0").decode().split("\0")

        if not match_command(argv, cwd, run):
            return result

        second = start_ticks((proc / "stat").read_text())

        if first != second or read_bounded(lock).strip() != raw:
            return result

        result.update(
            identity_verified=True,
            state="PROCESS_MATCH",
            pid=pid,
            start_ticks=first,
        )

    except (OSError, ValueError, IndexError, UnicodeError):
        pass

    return result
