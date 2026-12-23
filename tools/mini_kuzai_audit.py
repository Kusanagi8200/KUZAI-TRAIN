"""Metadata-only validation of the Mini-Kuzai source review.

No upstream clone, import, training, data read, checkpoint read or GPU access.
The recorded upstream blob and SHA-256 identities were checked during review;
CI validates the committed evidence, not the live external repository.
"""
import json

SOURCE_COMMIT = "91ee77ab7b3443fbb0be1d220f578de2f2dc356f"
EVIDENCE_PATH = "docs/steps/STEP-02B-MINI-KUZAI-SOURCE-EVIDENCE.json"
EVIDENCE_SHA256 = "f70f81e46551c77469e698ae31c6b790b9fbd3592b3abb291e77a432915da945"
OBSERVATIONS = {
    "MODEL_PARAMETERS": 1184512,
    "MODEL_VOCAB_SIZE": 1024,
    "MODEL_CONTEXT_LENGTH": 2048,
    "HISTORICAL_V81_TRAIN_PASS": 1,
    "HISTORICAL_V81_FINAL_STEPS": 136,
    "HISTORICAL_V81_FINAL_EXPOSURE": 1181302,
    "HISTORICAL_V81_WINDOW_CLOSED": 1,
    "HISTORICAL_V86_CONTROLLED_PASS": 1,
    "HISTORICAL_V86_CPU_REPLICAS": 2,
    "HISTORICAL_V86_PEAK_MEMORY_AVAILABLE": 0
}
GUARDS = {
    "STATIC_AUDIT_ONLY": 1,
    "SOURCE_FILES_REVIEWED": 20,
    "SOURCE_MANIFEST_PASS": 1,
    "EXTERNAL_SOURCE_RECHECK_IN_CI": 0,
    "MINI_KUZAI_WRITES": 0,
    "TRAINER_IMPORTED": 0,
    "CORPUS_ACCESS": 0,
    "CHECKPOINT_ACCESS": 0,
    "RUNTIME_MEASURED": 0,
    "V87_STARTED": 0,
}
METRICS = tuple(OBSERVATIONS) + tuple(GUARDS)


def validate(data):
    expected = {**OBSERVATIONS, **GUARDS}
    if (not isinstance(data, dict) or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values())
            or data != expected):
        raise ValueError("Invalid Mini-Kuzai static audit metrics")
    return dict(data)


def verify_manifest(raw):
    from tools import gogit as g
    g.require(g.sha256(raw) == EVIDENCE_SHA256, "SOURCE_EVIDENCE_SHA_MISMATCH")
    value = json.loads(raw)
    g.require(value["source_repository"] == "Kusanagi8200/Mini-Kuzai"
              and value["source_commit"] == SOURCE_COMMIT
              and value["evidence_scope"] == "PUBLIC_SOURCE_AND_AGGREGATE_REPORTS_ONLY"
              and value["schema_version"] == 1, "SOURCE_EVIDENCE_IDENTITY_MISMATCH")
    sources = value["sources"]
    paths = [entry["path"] for entry in sources]
    g.require(len(paths) == len(set(paths)) == GUARDS["SOURCE_FILES_REVIEWED"]
              and paths == sorted(paths), "SOURCE_EVIDENCE_COUNT_MISMATCH")
    for entry in sources:
        name = entry["path"]
        g.require(not name.startswith("data/") and "blind" not in name.lower()
                  and set(entry) == {"path", "git_blob", "sha256", "size"}
                  and g.HEX40.fullmatch(entry["git_blob"])
                  and g.HEX64.fullmatch(entry["sha256"])
                  and type(entry["size"]) is int and entry["size"] > 0,
                  "SOURCE_EVIDENCE_ENTRY_INVALID")
    return validate({**value["observations"], **GUARDS})


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_02A)
    final_audit.verify_source(root, prior, head)
    return verify_manifest(g.read_safe(root / EVIDENCE_PATH))
