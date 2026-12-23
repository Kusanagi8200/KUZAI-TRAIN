"""GOGIT audit of read-only ecosystem projection, without external writes."""
from tools import ecosystem_projection as p

EXPECTED = {"AGENTS_SOURCE_FILES_REVIEWED": 10, "HISTORICAL_SNAPSHOT_PASS": 1,
            "SYNC_RECEIPT_HISTORY_PASS": 1, "LIVE_TRAINING_STATE_KNOWN": 0,
            "LIVE_RESOURCE_MEASURED": 0, "AGENTS_WRITES": 0, "MONITOR_WRITES": 0,
            "MINI_KUZAI_WRITES": 0, "TRAINER_IMPORTED": 0, "CORPUS_ACCESS": 0,
            "CHECKPOINT_ACCESS": 0, "V87_STARTED": 0}
METRICS = tuple(EXPECTED)


def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid read-only ecosystem projection metrics")
    return dict(data)


def collect(root, head):
    projection, count = p.build(root, head)
    p.validate_snapshot(projection)
    return validate({**EXPECTED, "AGENTS_SOURCE_FILES_REVIEWED": count})
