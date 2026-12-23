"""Passive projection of observed native training metadata."""
import math

from tools.live_training import counter, parse_metrics
from tools.live_state import correlate


def temporal_match(process_started, manifest_started,
                   lock_modified, now):
    values = (
        process_started, manifest_started,
        lock_modified, now,
    )

    if not all(
        type(v) in (int, float) and math.isfinite(v)
        for v in values
    ):
        return False

    return (
        0 < process_started <= now
        and process_started - 2 <= lock_modified <= now
        and lock_modified - 2 <= manifest_started <= now
    )


def project_active(manifest, raw_metrics, *,
                   process_verified, source_verified,
                   lock_present, process_started,
                   lock_modified, metrics_modified,
                   now, freshness_seconds=30):

    if manifest["schema_version"] != "v62-margin-run-1":
        raise ValueError("Unsupported manifest schema")

    if manifest["status"] != "RUNNING":
        raise ValueError("Running manifest required")

    started = counter(manifest["started_unix"])
    max_steps = counter(manifest["max_optimizer_steps"])
    max_tokens = counter(manifest["max_exposure_tokens"])

    if not max_steps or not max_tokens:
        raise ValueError("Invalid budget")

    temporal_ok = temporal_match(
        process_started, started, lock_modified, now
    )

    rows = parse_metrics(raw_metrics)

    training = [r for r in rows if r["type"] == "train_step"]
    validation = [r for r in rows if r["type"] == "validation"]

    last = training[-1] if training else None
    step = last["step"] if last else 0
    tokens = last["exposure_tokens"] if last else 0

    fresh = (
        bool(rows)
        and temporal_ok
        and type(metrics_modified) in (int, float)
        and math.isfinite(metrics_modified)
        and started - 2 <= metrics_modified <= now
        and now - metrics_modified <= freshness_seconds
    )

    state = correlate(
        manifest_state="RUNNING",
        process_verified=process_verified,
        lock_present=lock_present,
        source_verified=source_verified,
        temporal_verified=temporal_ok,
        metrics_fresh=fresh,
    )

    observed = state == "RUNNING_OBSERVED"

    return {
        "schema_version": 1,
        "state": state,
        "live": observed,
        "temporal_verified": temporal_ok,
        "metrics_fresh": fresh,
        "optimizer_steps": step if observed else None,
        "exposure_tokens": tokens if observed else None,
        "max_optimizer_steps": max_steps,
        "max_exposure_tokens": max_tokens,
        "step_budget_percent": (
            min(100.0, 100.0 * step / max_steps)
            if observed else None
        ),
        "token_budget_percent": (
            min(100.0, 100.0 * tokens / max_tokens)
            if observed else None
        ),
        "elapsed_seconds": (
            now - started if observed else None
        ),
        "last_training": last if observed else None,
        "last_validation": (
            validation[-1] if observed and validation else None
        ),
        "tokens_per_second": None,
        "eta_seconds": None,
    }
