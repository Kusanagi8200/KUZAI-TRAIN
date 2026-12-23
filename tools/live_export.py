"""Atomic training supervision snapshot export."""
import hashlib
import json
import os
import tempfile
import time
from pathlib import Path

from tools.live_training import read_bounded
from tools.live_collector import collect
from tools.live_process import inspect_process
from tools.live_rates import derive_rates


def canonical(data):
    return json.dumps(
        data,
        sort_keys=True,
        separators=(",", ":"),
        allow_nan=False,
    ).encode()


def envelope(payload):
    return {
        "schema_version": 1,
        "sha256": hashlib.sha256(canonical(payload)).hexdigest(),
        "payload": payload,
    }


def atomic_write(path, data, mode=0o600):
    path = Path(path)

    if not path.is_absolute():
        raise ValueError("Absolute output path required")

    if path.parent.resolve() != path.parent:
        raise ValueError("Unsafe output directory")

    if path.is_symlink():
        raise ValueError("Unsafe output file")

    fd, temporary = tempfile.mkstemp(
        prefix=".snapshot-",
        dir=path.parent,
    )

    try:
        with os.fdopen(fd, "wb") as stream:
            os.fchmod(stream.fileno(), mode)
            stream.write(canonical(data) + bytes([10]))
            stream.flush()
            os.fsync(stream.fileno())

        os.replace(temporary, path)

        directory = os.open(
            path.parent,
            os.O_RDONLY | os.O_DIRECTORY,
        )

        try:
            os.fsync(directory)
        finally:
            os.close(directory)

    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def read_previous(path):
    try:
        data = json.loads(read_bounded(path))

        if data["schema_version"] != 1:
            return None

        payload = data["payload"]

        if envelope(payload)["sha256"] != data["sha256"]:
            return None

        return payload

    except (OSError, ValueError, KeyError, TypeError):
        return None


def build_sample(observation, process, monotonic, boot_id):
    if observation["state"] != "RUNNING_OBSERVED":
        return None

    if observation["live"] is not True:
        return None

    if process["identity_verified"] is not True:
        return None

    metrics = observation["metrics"]

    return {
        "state": observation["state"],
        "live": True,
        "run_id": observation["run_id"],
        "pid": process["pid"],
        "start_ticks": process["start_ticks"],
        "boot_id": boot_id,
        "observed_monotonic": monotonic,
        "optimizer_steps": metrics["optimizer_steps"],
        "exposure_tokens": metrics["exposure_tokens"],
        "max_optimizer_steps": metrics["max_optimizer_steps"],
        "max_exposure_tokens": metrics["max_exposure_tokens"],
    }


def export_once(run_dir, state_dir):
    run = Path(run_dir)
    directory = Path(state_dir)

    if directory.resolve() != directory:
        raise ValueError("Unsafe state directory")

    info = directory.stat()

    if info.st_uid != os.geteuid() or info.st_mode & 0o022:
        raise ValueError("Unsafe state directory permissions")

    private = directory / "previous.json"
    public = directory / "snapshot.json"

    previous = read_previous(private)

    process_before = inspect_process(run)
    observation = collect(run)
    process_after = inspect_process(run)

    sample = None

    if observation["live"] is True:
        if process_before != process_after:
            observation.update(
                state="UNVERIFIED",
                live=False,
                metrics=None,
            )
        elif process_after["identity_verified"] is not True:
            observation.update(
                state="UNVERIFIED",
                live=False,
                metrics=None,
            )
        else:
            boot_id = Path(
                "/proc/sys/kernel/random/boot_id"
            ).read_text().strip()

            sample = build_sample(
                observation,
                process_after,
                time.monotonic(),
                boot_id,
            )

    rates = derive_rates(previous, sample)

    payload = {
        "schema_version": 1,
        "generated_unix": int(time.time()),
        "observation": observation,
        "rates": rates,
        "training_authority": False,
    }

    atomic_write(private, envelope(sample), 0o600)
    atomic_write(public, envelope(payload), 0o644)

    return payload
