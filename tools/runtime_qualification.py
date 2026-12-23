"""Validate bounded operator-reported STEP 03 evidence, never run a GPU probe."""
import json

EVIDENCE = "docs/steps/STEP-03-OPERATOR-EVIDENCE.json"
EXPECTED = {
    "OPERATOR_EVIDENCE": 1,
    "LOCAL_SYNC_PASS": 1,
    "BACKUP_INTEGRITY_PASS": 1,
    "RUNTIME_INVENTORY_PASS": 1,
    "VENV_ISOLATED": 1,
    "PYTHON_MAJOR": 3,
    "PYTHON_MINOR": 12,
    "PYTHON_PATCH": 3,
    "TORCH_MAJOR": 2,
    "TORCH_MINOR": 13,
    "TORCH_PATCH": 0,
    "TORCH_CUDA_MAJOR": 13,
    "TORCH_CUDA_MINOR": 0,
    "TORCH_IMPORTED": 1,
    "SM120_NATIVE": 1,
    "VRAM_TOTAL_MIB": 8151,
    "VRAM_FREE_INVENTORY_MIB": 1667,
    "VRAM_FREE_BEFORE_MIB": 1667,
    "VRAM_FREE_AFTER_MIB": 1667,
    "VRAM_USED_AFTER_MIB": 6040,
    "RAM_TOTAL_MIB": 31776,
    "RAM_AVAILABLE_MIB": 30066,
    "STORAGE_AVAILABLE_REPORTED_GIB": 831,
    "CUDA_RUNTIME_PASS": 1,
    "BF16_RUNTIME_PASS": 1,
    "INFERENCE_SERVICE_PASS": 1,
    "LOCAL_QUALIFICATION_PASS": 1,
    "CI_GPU_PROBE_RERUN": 0,
    "CI_LIVE_HOST_VERIFIED": 0,
    "REAL_PERMIT_CREATED": 0,
    "TRAINER_IMPORTED": 0,
    "MODEL_LOADED": 0,
    "CORPUS_ACCESS": 0,
    "CHECKPOINT_ACCESS": 0,
    "MINI_KUZAI_WRITES": 0,
    "V87_STARTED": 0
}
METRICS = tuple(EXPECTED)


def validate(data):
    # This is an immutable observation, not a live resource admission decision.
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid STEP 03 operator evidence")
    if not (1536 <= data["VRAM_FREE_BEFORE_MIB"] <= data["VRAM_TOTAL_MIB"]
            and data["VRAM_FREE_AFTER_MIB"] == data["VRAM_FREE_BEFORE_MIB"]
            and data["VRAM_USED_AFTER_MIB"] + data["VRAM_FREE_AFTER_MIB"] <= data["VRAM_TOTAL_MIB"]
            and 0 < data["RAM_AVAILABLE_MIB"] <= data["RAM_TOTAL_MIB"]):
        raise ValueError("Inconsistent resource snapshots")
    return dict(data)


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_02C)
    final_audit.verify_source(root, prior, head)
    evidence = json.loads(g.read_safe(root / EVIDENCE))
    g.require(set(evidence) == {"schema_version", "evidence_scope", "metrics"}
              and type(evidence["schema_version"]) is int and evidence["schema_version"] == 1
              and evidence["evidence_scope"] == "OPERATOR_REPORTED_FHC2_TERMINAL",
              "INVALID_RUNTIME_EVIDENCE")
    return validate(evidence["metrics"])
