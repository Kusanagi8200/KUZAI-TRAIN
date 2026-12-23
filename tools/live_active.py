"""Read-only active run observation."""
import json
import os
import stat
import time
from pathlib import Path

from tools.live_training import read_bounded
from tools.live_process import inspect_process
from tools.live_projection import project_active


def boot_time():
    return next(
        int(line.split()[1])
        for line in Path("/proc/stat").read_text().splitlines()
        if line.startswith("btime ")
    )


def signature(path):
    s = path.lstat()
    if not stat.S_ISREG(s.st_mode):
        raise ValueError("Invalid metadata file")
    return (
        s.st_dev, s.st_ino, s.st_size,
        s.st_mtime_ns, s.st_ctime_ns,
    )


def collect_active(run, process, verify_sources):
    try:
        if process["identity_verified"] is not True:
            return None

        paths = (
            run / ".training.lock",
            run / "RUN-MANIFEST.json",
            run / "metrics.jsonl",
        )

        before = tuple(signature(p) for p in paths)

        lock = read_bounded(paths[0]).strip()
        manifest = json.loads(read_bounded(paths[1]))
        metrics = read_bounded(paths[2])

        if lock != str(process["pid"]).encode():
            return None

        if manifest.get("run_dir") != str(run):
            return None

        if manifest.get("blind_test_during_training") is not False:
            return None

        started = (
            boot_time()
            + process["start_ticks"] / os.sysconf("SC_CLK_TCK")
        )

        if not verify_sources():
            return None

        if inspect_process(run) != process:
            return None

        after = tuple(signature(p) for p in paths)

        if before != after:
            return None

        return project_active(
            manifest,
            metrics,
            process_verified=True,
            source_verified=True,
            lock_present=True,
            process_started=started,
            lock_modified=before[0][3] / 10**9,
            metrics_modified=before[2][3] / 10**9,
            now=time.time(),
        )

    except (
        OSError, ValueError, KeyError, TypeError,
        OverflowError, StopIteration, IndexError,
    ):
        return None
