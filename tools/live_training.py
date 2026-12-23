"""Read-only native V62 training metrics projection."""
import json
import math
import os
import stat
from pathlib import Path

MAX_BYTES = 16 * 1024 * 1024

TRAIN_FIELDS = (
    "step", "exposure_tokens", "step_exposure_tokens",
    "predicted_tokens", "train_loss", "learning_rate",
    "preclip_gradient_norm",
)

VALIDATION_FIELDS = (
    "step", "exposure_tokens", "validation_loss",
)


def read_bounded(path):
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    try:
        info = os.fstat(fd)
        if not stat.S_ISREG(info.st_mode):
            raise ValueError("Invalid file type")
        if info.st_size > MAX_BYTES:
            raise ValueError("File exceeds size limit")
        with os.fdopen(fd, "rb", closefd=False) as stream:
            data = stream.read(MAX_BYTES + 1)
        if len(data) > MAX_BYTES:
            raise ValueError("File exceeds size limit")
        return data
    finally:
        os.close(fd)


def counter(value):
    if type(value) is not int or not 0 <= value <= 10**12:
        raise ValueError("Invalid counter")
    return value


def metric(value):
    if type(value) not in (int, float):
        raise ValueError("Invalid metric type")
    if not math.isfinite(value) or value < 0:
        raise ValueError("Invalid metric value")
    return value


def parse_metrics(data):
    rows = []
    lines = data.splitlines()
    if data and not data.endswith(b"\n"):
        lines = lines[:-1]

    previous = None
    for line in lines:
        if not line.strip():
            continue

        row = json.loads(line)
        kind = row["type"]

        if kind == "train_step":
            fields = TRAIN_FIELDS
        elif kind == "validation":
            fields = VALIDATION_FIELDS
        else:
            raise ValueError("Unknown event type")

        clean = {"type": kind}

        for key in fields:
            value = row[key]
            if key in (
                "step", "exposure_tokens",
                "step_exposure_tokens", "predicted_tokens"
            ):
                clean[key] = counter(value)
            else:
                clean[key] = metric(value)

        if previous is not None:
            if clean["step"] < previous["step"]:
                raise ValueError("Step regression")
            if clean["exposure_tokens"] < previous["exposure_tokens"]:
                raise ValueError("Token regression")

        previous = clean
        rows.append(clean)

    return rows


def project_history(run_dir):
    run_dir = Path(run_dir)

    if not run_dir.is_absolute():
        raise ValueError("Absolute run directory required")
    if run_dir.resolve() != run_dir:
        raise ValueError("Unsafe run directory")

    manifest = json.loads(
        read_bounded(run_dir / "RUN-MANIFEST.json")
    )

    if manifest["schema_version"] != "v62-margin-run-1":
        raise ValueError("Unsupported manifest schema")

    if manifest["status"] != "STOPPED":
        raise ValueError("Historical run required")

    if os.path.lexists(run_dir / ".training.lock"):
        raise ValueError("Training lock present")

    summary = json.loads(
        read_bounded(run_dir / "RUN-SUMMARY.json")
    )

    if summary["schema_version"] != "v62-margin-run-summary-1":
        raise ValueError("Unsupported summary schema")

    if summary["status"] != "STOPPED":
        raise ValueError("Invalid summary status")

    rows = parse_metrics(
        read_bounded(run_dir / "metrics.jsonl")
    )

    training = [r for r in rows if r["type"] == "train_step"]
    validation = [r for r in rows if r["type"] == "validation"]

    return {
        "schema_version": 1,
        "source": "NATIVE_V62",
        "historical": True,
        "live": False,
        "state": "STOPPED",
        "training_events": len(training),
        "validation_events": len(validation),
        "last_training": training[-1] if training else None,
        "last_validation": validation[-1] if validation else None,
        "max_optimizer_steps": counter(manifest["max_optimizer_steps"]),
        "max_exposure_tokens": counter(manifest["max_exposure_tokens"]),
        "optimizer_steps": counter(summary["optimizer_steps"]),
        "exposure_tokens": counter(summary["exposure_tokens"]),
    }
