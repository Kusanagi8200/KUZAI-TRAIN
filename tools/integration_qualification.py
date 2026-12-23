"""Validate operator-reported integration evidence, not live host state."""
import json

EVIDENCE = 'docs/steps/STEP-05J-OPERATOR-EVIDENCE.json'
EXPECTED = {'OPERATOR_EVIDENCE': 1, 'AGENTS_CPU_TESTS_PASS': 190, 'AGENTS_REMOTE_CI_PASS': 1, 'AUTO_COUNT_TEST_PASS': 0, 'AUTO_FACTUAL_TESTS_RUN': 3, 'AUTO_FACTUAL_TESTS_PASS': 0, 'CONTROLLED_SSE_TESTS_RUN': 3, 'CONTROLLED_SSE_TESTS_PASS': 3, 'AGENT_RUNTIME_TESTS_RUN': 3, 'AGENT_RUNTIME_TESTS_PASS': 3, 'MONITOR_BATCHES_PASS': 3, 'MONITOR_REQUESTS_PASS': 6, 'MONITOR_TOOLS_PASS': 3, 'MONITOR_PHP_PASS': 1, 'MONITOR_HTTP_PASS': 1, 'DB_INTEGRITY_PASS': 1, 'RUNTIME_INTEGRITY_PASS': 1, 'BACKUP_INTEGRITY_PASS': 1, 'HISTORICAL_GPU_TOTAL_MIB': 8151, 'HISTORICAL_DATA_ONLY': 1, 'AGENTS_SERVICE_RESTARTED_HISTORICAL': 1, 'LLAMA_PID_UNCHANGED': 1, 'CI_LIVE_HOST_VERIFIED': 0, 'CI_INFERENCE_RERUN': 0, 'V87_STARTED': 0}
METRICS = tuple(EXPECTED)

def validate(data):
    if (type(data) is not dict or set(data) != set(METRICS)
            or any(type(v) is not int for v in data.values())
            or data != EXPECTED):
        raise ValueError("Invalid integration evidence")
    return dict(data)

def collect(root, head):
    from tools import gogit as g, final_audit
    prior = g.historical_step(root, g.STEP_05C1)
    final_audit.verify_source(root, prior, head)
    evidence = json.loads(g.read_safe(root / EVIDENCE))
    g.require(set(evidence) == {"schema_version", "evidence_scope", "metrics"}
              and type(evidence["schema_version"]) is int
              and evidence["schema_version"] == 1
              and evidence["evidence_scope"] == "OPERATOR_REPORTED_FHC2_TERMINAL",
              "INVALID_INTEGRATION_EVIDENCE")
    return validate(evidence["metrics"])
