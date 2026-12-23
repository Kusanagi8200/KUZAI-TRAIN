"""CI evidence for the sync receipt publisher; never publishes to a real remote."""
EXPECTED = {"SYNC_RECEIPT_FIXTURES_ONLY": 1, "LIVE_FHC2_SYNC_EXECUTED_IN_CI": 0,
            "LIVE_RECEIPT_PUBLISHED_IN_CI": 0, "V87_STARTED": 0, "CORPUS_ACCESS": 0,
            "CHECKPOINT_ACCESS": 0, "TRAINER_IMPORTED": 0, "MINI_KUZAI_WRITES": 0}
METRICS = tuple(EXPECTED)


def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid fixture-only sync receipt metrics")
    return dict(data)


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_04)
    final_audit.verify_source(root, prior, head)
    return dict(EXPECTED)
