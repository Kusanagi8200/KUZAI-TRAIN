"""Read-only native training collector."""
import hashlib
import time
from pathlib import Path

from tools.live_training import project_history, read_bounded
from tools.live_process import inspect_process, RUN_ROOT
from tools.live_state import correlate
from tools.live_active import collect_active

REPO = Path("/root/GitHub-Mini-Kuzai/Mini-Kuzai")

SOURCE_HASHES = {
    "tools/train_v62_margin.py":
        "c54ace8450d2f647c00944418170b237d875394d2568866c5b7f74c0aaef9317",
    "mini_kuzai/phase03_v62_trainer.py":
        "5f8a43c12c8b36da462cc2e3823143051cb6642435013a964280f93c93ab123a",
}


def verify_sources():
    try:
        return all(
            hashlib.sha256(read_bounded(REPO / name)).hexdigest() == digest
            for name, digest in SOURCE_HASHES.items()
        )
    except (OSError, ValueError):
        return False


def collect(run_dir):
    run = Path(run_dir)

    if run.parent != RUN_ROOT or run.resolve() != run:
        raise ValueError("Run directory outside scope")

    process = inspect_process(run)
    source_ok = verify_sources()

    result = {
        "schema_version": 1,
        "observed_at": int(time.time()),
        "run_id": run.name,
        "state": "UNKNOWN",
        "source_verified": source_ok,
        "process_verified": process["identity_verified"],
        "metrics": None,
        "live": False,
    }

    if process["state"] == "NO_LOCK":
        try:
            history = project_history(run)
        except (OSError, ValueError, KeyError, TypeError):
            return result

        result["state"] = correlate(
            manifest_state="STOPPED",
            process_verified=False,
            lock_present=False,
            source_verified=source_ok,
            temporal_verified=False,
            metrics_fresh=False,
        )
        result["metrics"] = history

    elif process["identity_verified"]:
        result["state"] = "UNVERIFIED"
        if source_ok:
            active = collect_active(run, process, verify_sources)
            if active is not None:
                result["state"] = active["state"]
                result["live"] = active["live"]
                result["metrics"] = active

    return result
