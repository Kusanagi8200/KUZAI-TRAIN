"""GOGIT metrics for synthetic interface-contract validation only."""

EXPECTED = {
    "CONTRACT_SYNTHETIC_ONLY": 1,
    "CONTRACT_EXECUTION_AUTHORIZED": 0,
    "REAL_PERMIT_CREATED": 0,
    "MINI_KUZAI_WRITES": 0,
    "TRAINER_IMPORTED": 0,
    "CORPUS_ACCESS": 0,
    "CHECKPOINT_ACCESS": 0,
    "RUNTIME_MEASURED": 0,
    "V87_STARTED": 0,
}
METRICS = tuple(EXPECTED)


def metrics():
    return dict(EXPECTED)


def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid fixture-only adapter contract metrics")
    return dict(data)


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_02B)
    final_audit.verify_source(root, prior, head)
    return metrics()
