"""Pinned public technical evidence projection. No live telemetry or service I/O."""
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from tools import gogit as g, gogit_sync, final_audit

AGENTS_SOURCE = "61273ea9dc699cd24c1071a0c28b36f168265da5"
MANIFEST = "docs/steps/STEP-05A-AGENTS-SOURCE-EVIDENCE.json"
MANIFEST_SHA256 = "727f0bb4267e8b221a428dad4daed3d3ef5fbd318daf61be1cc82817f418891e"
RECEIPT_SOURCE = "f46d7f573fa6aa2f323bde5544bf5907b0de2186"
RECEIPT_COMMIT = "129eb0a3349846d9f1504b8cfa5a3a9f381694a4"
RECEIPT_STEP = "KUZAI-TRAIN-SYNC-F46D7F573FA6AA2F323BDE5544BF5907B0DE2186"
RECEIPT_HISTORY = "reports/sync/history/" + RECEIPT_STEP


def verify_manifest(raw):
    g.require(g.sha256(raw) == MANIFEST_SHA256, "AGENTS_SOURCE_EVIDENCE_SHA_MISMATCH")
    data = json.loads(raw)
    g.require(set(data) == {"schema_version", "source_repository", "source_commit",
                           "evidence_scope", "sources"}
              and type(data["schema_version"]) is int and data["schema_version"] == 1
              and data["source_repository"] == "Kusanagi8200/KUZAI-AGENTS"
              and data["source_commit"] == AGENTS_SOURCE
              and data["evidence_scope"] == "PUBLIC_SOURCE_ONLY", "AGENTS_SOURCE_EVIDENCE_INVALID")
    paths = [entry["path"] for entry in data["sources"]]
    g.require(len(paths) == len(set(paths)) == 10, "AGENTS_SOURCE_COUNT_INVALID")
    for entry in data["sources"]:
        g.require(set(entry) == {"path", "git_blob", "sha256", "size"}
                  and g.HEX40.fullmatch(entry["git_blob"]) and g.HEX64.fullmatch(entry["sha256"])
                  and type(entry["size"]) is int and 0 < entry["size"] <= 131072,
                  "AGENTS_SOURCE_ENTRY_INVALID")
    return len(paths)


def verify_receipt(raw, text, technical, publisher):
    receipt = json.loads(raw)
    gogit_sync.validate_receipt(receipt)
    g.require(g.serialize(receipt) == raw and gogit_sync.render(receipt) == text
              and receipt["step_id"] == RECEIPT_STEP and receipt["source_commit"] == RECEIPT_SOURCE
              and receipt["technical_step_id"] == technical["step_id"] == g.STEP_04B
              and receipt["technical_report_sha256"] == g.sha256(g.serialize(technical))
              and receipt["publisher_sha256"] == g.sha256(publisher),
              "SYNC_RECEIPT_EVIDENCE_MISMATCH")
    return receipt


def validate_snapshot(data):
    g.require(type(data) is dict and set(data) == {"schema_version", "project", "historical",
              "live_training_state", "live_resource_state", "provenance", "qualification"},
              "PROJECTION_SCHEMA")
    g.require(type(data["schema_version"]) is int and data["schema_version"] == 1
              and data["project"] == "KUZAI-TRAIN" and data["historical"] is True
              and data["live_training_state"] == data["live_resource_state"] == "UNKNOWN",
              "PROJECTION_SCOPE")
    provenance = data["provenance"]
    g.require(type(provenance) is dict and provenance == {
        "runtime_step": g.STEP_03, "contract_step": g.STEP_04,
        "receipt_qualification_step": g.STEP_04B, "receipt_publication_commit": RECEIPT_COMMIT,
        "receipt_source_commit": RECEIPT_SOURCE, "agents_source_commit": AGENTS_SOURCE},
        "PROJECTION_PROVENANCE")
    metrics = data["qualification"]
    expected = {"cuda_synthetic_probe_pass": 1, "bf16_synthetic_probe_pass": 1,
                "resource_telemetry_fixture_pass": 1, "sync_receipt_pass": 1,
                "cpu_tests_passed": 91, "historical_gpu_total_mib": 8151,
                "historical_gpu_free_mib": 1667, "training_started_in_technical_step": 0,
                "v87_started_in_technical_step": 0}
    g.require(type(metrics) is dict and metrics == expected
              and all(type(v) is int for v in metrics.values()), "PROJECTION_METRICS")
    return data


def build(root, head):
    count = verify_manifest(g.read_safe(root / MANIFEST))
    reports = {}
    for step in (g.STEP_03, g.STEP_04, g.STEP_04B):
        reports[step] = g.historical_step(root, step)
        final_audit.verify_source(root, reports[step], head)
    g.git(root, "merge-base", "--is-ancestor", RECEIPT_COMMIT, head)
    g.require(g.git(root, "rev-parse", RECEIPT_COMMIT + "^") == RECEIPT_SOURCE,
              "RECEIPT_PARENT_MISMATCH")
    paths = sorted([RECEIPT_HISTORY + ".json", RECEIPT_HISTORY + ".txt",
                    "reports/sync/latest.json", "reports/sync/latest.txt"])
    g.require(sorted(g.git(root, "diff-tree", "--no-commit-id", "--name-only", "-r",
                           RECEIPT_COMMIT).splitlines()) == paths, "RECEIPT_COMMIT_SCOPE")
    raw = final_audit.git_blob(root, RECEIPT_COMMIT, RECEIPT_HISTORY + ".json")
    txt = final_audit.git_blob(root, RECEIPT_COMMIT, RECEIPT_HISTORY + ".txt")
    g.require(raw == final_audit.git_blob(root, RECEIPT_COMMIT, "reports/sync/latest.json")
              and txt == final_audit.git_blob(root, RECEIPT_COMMIT, "reports/sync/latest.txt")
              and raw == g.read_safe(root / (RECEIPT_HISTORY + ".json"))
              and txt == g.read_safe(root / (RECEIPT_HISTORY + ".txt")), "RECEIPT_HISTORY_MISMATCH")
    verify_receipt(raw, txt, reports[g.STEP_04B],
                   final_audit.git_blob(root, RECEIPT_SOURCE, gogit_sync.PUBLISHER))
    rt, contract, ci = (reports[s]["metrics"] for s in (g.STEP_03, g.STEP_04, g.STEP_04B))
    result = {"schema_version": 1, "project": "KUZAI-TRAIN", "historical": True,
              "live_training_state": "UNKNOWN", "live_resource_state": "UNKNOWN",
              "provenance": {"runtime_step": g.STEP_03, "contract_step": g.STEP_04,
                             "receipt_qualification_step": g.STEP_04B,
                             "receipt_publication_commit": RECEIPT_COMMIT,
                             "receipt_source_commit": RECEIPT_SOURCE,
                             "agents_source_commit": AGENTS_SOURCE},
              "qualification": {"cuda_synthetic_probe_pass": rt["CUDA_RUNTIME_PASS"],
                                "bf16_synthetic_probe_pass": rt["BF16_RUNTIME_PASS"],
                                "resource_telemetry_fixture_pass": contract["RESOURCE_TELEMETRY_CONTRACT_PASS"],
                                "sync_receipt_pass": 1,
                                "cpu_tests_passed": ci["SELFTEST_RUN"] - ci["SELFTEST_FAIL"],
                                "historical_gpu_total_mib": rt["VRAM_TOTAL_MIB"],
                                "historical_gpu_free_mib": rt["VRAM_FREE_AFTER_MIB"],
                                "training_started_in_technical_step": ci["TRAINING_STARTED"],
                                "v87_started_in_technical_step": ci["V87_STARTED"]}}
    return validate_snapshot(result), count


def main():
    # Output only the bounded projection. No deployment, network or file creation.
    projection, _ = build(ROOT, g.git(ROOT, "rev-parse", "HEAD"))
    print(json.dumps(projection, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
