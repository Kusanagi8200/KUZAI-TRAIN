"""GOGIT metrics for STEP 04 synthetic contract, not live qualification."""

EXPECTED = {
    "RESOURCE_REVIEW_FIXTURES_ONLY": 1,
    "TELEMETRY_REVIEW_FIXTURES_ONLY": 1,
    "LIVE_LOCK_ACQUIRED": 0,
    "GPU_RESERVATION_CREATED": 0,
    "STOP_DISPATCHED": 0,
    "LIVE_TELEMETRY_COLLECTED": 0,
    "REAL_PERMIT_CREATED": 0,
    "TRAINER_IMPORTED": 0,
    "CORPUS_ACCESS": 0,
    "CHECKPOINT_ACCESS": 0,
    "MINI_KUZAI_WRITES": 0,
    "V87_STARTED": 0,
}
METRICS = tuple(EXPECTED)


def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid fixture-only resource and telemetry metrics")
    return dict(data)


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_03)
    final_audit.verify_source(root, prior, head)
    return dict(EXPECTED)
