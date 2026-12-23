"""Validate pinned KUZAI-AGENTS CPU/source evidence; never contact live services."""
import json

EVIDENCE = "docs/steps/STEP-05B-AGENTS-BINDING-EVIDENCE.json"
EVIDENCE_SHA256 = "86cfa665fe708773a1c25df627423a943d686fcded7a954190ab0e3533c556fb"
EXPECTED = {
    "AGENTS_SOURCE_FILES_VERIFIED": 15,
    "AGENTS_CPU_RUN_ID": 51357185147,
    "AGENTS_CPU_JOB_ID": 158667677994,
    "AGENTS_CPU_TEST_COUNT": 182,
    "AGENTS_CPU_TEST_FAIL": 0,
    "AGENTS_PR_PROVENANCE_RUN_ID": 51356943726,
    "AGENTS_TOOL_BINDING_FIXTURES_PASS": 1,
    "MONITOR_BOUNDARY_FIXTURES_PASS": 1,
    "AGENTS_RUNTIME_DEPLOYED": 0,
    "MONITOR_DEPLOYED": 0,
    "LIVE_AGENT_CALLED": 0,
    "LIVE_TELEMETRY_COLLECTED": 0,
    "MINI_KUZAI_WRITES": 0,
    "TRAINER_IMPORTED": 0,
    "CORPUS_ACCESS": 0,
    "CHECKPOINT_ACCESS": 0,
    "V87_STARTED": 0
}
METRICS = tuple(EXPECTED)


def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values()) or data != EXPECTED):
        raise ValueError("Invalid fixture-only agent binding metrics")
    return dict(data)


def verify_manifest(raw):
    from tools import gogit as g
    g.require(g.sha256(raw) == EVIDENCE_SHA256, "AGENTS_BINDING_EVIDENCE_SHA_MISMATCH")
    data = json.loads(raw)
    g.require(set(data) == {"schema_version","evidence_scope","repository","source_commit","run_id",
                            "job_id","run_attempt","test_count","test_fail","pr_number","pr_head",
                            "pr_cpu_run_id","pr_provenance_run_id","snapshot_sha256","sources"}
              and type(data["schema_version"]) is int and data["schema_version"] == 1
              and data["repository"] == "Kusanagi8200/KUZAI-AGENTS"
              and data["evidence_scope"] == "PUBLIC_GITHUB_CPU_CI_AND_SOURCE_REVIEW"
              and data["source_commit"] == "4eafe2904dc8fa51d0258ea0ebda563163a5b4f5"
              and data["snapshot_sha256"] == "e00d506059467a1ee8b7cfaa7cd42304362cbbd2a72f2c9525d27e561286bde9"
              and g.HEX40.fullmatch(data["pr_head"]), "AGENTS_BINDING_EVIDENCE_INVALID")
    paths = [entry["path"] for entry in data["sources"]]
    g.require(len(paths) == len(set(paths)) == EXPECTED["AGENTS_SOURCE_FILES_VERIFIED"],
              "AGENTS_BINDING_SOURCE_COUNT")
    for entry in data["sources"]:
        g.require(set(entry) == {"path","git_blob","sha256","size"}
                  and g.HEX40.fullmatch(entry["git_blob"]) and g.HEX64.fullmatch(entry["sha256"])
                  and type(entry["size"]) is int and 0 < entry["size"] <= 131072,
                  "AGENTS_BINDING_SOURCE_INVALID")
    return validate({**EXPECTED, "AGENTS_SOURCE_FILES_VERIFIED": len(paths),
                     "AGENTS_CPU_RUN_ID": data["run_id"], "AGENTS_CPU_JOB_ID": data["job_id"],
                     "AGENTS_CPU_TEST_COUNT": data["test_count"], "AGENTS_CPU_TEST_FAIL": data["test_fail"],
                     "AGENTS_PR_PROVENANCE_RUN_ID": data["pr_provenance_run_id"]})


def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_05A)
    final_audit.verify_source(root, prior, head)
    return verify_manifest(g.read_safe(root / EVIDENCE))
