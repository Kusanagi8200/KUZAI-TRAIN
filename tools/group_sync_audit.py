"""CPU fixture evidence for grouped sync receipts, not live synchronization."""
EXPECTED = {"GROUP_SYNC_FIXTURES_ONLY": 1, "LEGACY_RECEIPT_COMPATIBILITY": 1,
            "LIVE_GROUP_SYNC_EXECUTED_IN_CI": 0, "LIVE_RECEIPT_PUBLISHED_IN_CI": 0,
            "AGENTS_RUNTIME_DEPLOYED": 0, "MONITOR_DEPLOYED": 0,
            "MINI_KUZAI_WRITES": 0, "TRAINER_IMPORTED": 0, "V87_STARTED": 0}
METRICS = tuple(EXPECTED)


def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid grouped synchronization fixture metrics")
    return dict(data)


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_05B)
    final_audit.verify_source(root, prior, head)
    return dict(EXPECTED)
