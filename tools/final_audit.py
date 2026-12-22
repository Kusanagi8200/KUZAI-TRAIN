"""Read-only closure audit for the KUZAI-TRAIN technical foundation."""

import json
import os
import re
import subprocess

from tools import gogit as g
from tools import python_env

HISTORY = (g.STEP, g.STEP_B, g.STEP_C, g.STEP_D, g.STEP_E)
PROOF = "reports/ci/KUZAI-TRAIN-01F-CPU-CI-PROOF-001.json"
RECEIPT = "reports/ci/KUZAI-TRAIN-01F-CPU-CI-PROOF-001.receipt.json"
FLAGS = ("HISTORY_PASS", "CI_PROOF_SHA256_PASS", "CI_PROOF_SOURCE_MATCH_PASS",
         "CI_RECEIPT_PASS", "GPU_IDENTITY_MATCH_PASS", "VENV_PREVIOUS_MATCH_PASS", "DOCS_PASS")
COUNTS = ("HISTORY_REPORTS_VERIFIED", "HISTORY_INPUT_HASHES_VERIFIED", "CI_PROOF_INPUTS_VERIFIED",
          "CI_PROOF_RUN_ID", "CI_PROOF_RUN_ATTEMPT", "CI_PROOF_JOB_ID")
METRICS = python_env.METRICS + FLAGS + COUNTS


def require(condition):
    if not condition:
        raise ValueError("Invalid foundation evidence")


def validate(metrics):
    require(isinstance(metrics, dict) and set(metrics) == set(METRICS))
    require(all(type(v) is int for v in metrics.values()))
    python_env.validate({key: metrics[key] for key in python_env.METRICS})
    require(all(metrics[key] == 1 for key in FLAGS))
    require(metrics["HISTORY_REPORTS_VERIFIED"] == len(HISTORY))
    require(metrics["HISTORY_INPUT_HASHES_VERIFIED"] == sum(len(g.STEP_INPUTS[s]) for s in HISTORY))
    require(metrics["CI_PROOF_INPUTS_VERIFIED"] == len(g.F_CI_INPUTS))
    require(0 < metrics["CI_PROOF_RUN_ID"] <= 10**15 and 0 < metrics["CI_PROOF_JOB_ID"] <= 10**15)
    require(0 < metrics["CI_PROOF_RUN_ATTEMPT"] <= 1000)
    return dict(metrics)


def git_blob(root, source, path):
    result = subprocess.run(["git", "show", f"{source}:{path}"], cwd=root, capture_output=True,
                            env=dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0"), timeout=30)
    require(result.returncode == 0)
    return result.stdout


def verify_source(root, report, head, *, current=False):
    source = report["source_commit"]
    g.git(root, "merge-base", "--is-ancestor", source, head)
    for path, digest in report["input_sha256"].items():
        require(g.sha256(git_blob(root, source, path)) == digest)
        if current:
            require(g.sha256(g.read_safe(root / path)) == digest)
    return len(report["input_sha256"])


def receipt_bytes(receipt):
    return (json.dumps(receipt, sort_keys=True, indent=2, ensure_ascii=True) + "\n").encode()


def verify_receipt(proof, receipt):
    g.validate_report(proof)
    require(proof["step_id"] == g.STEP_F_CI and proof["step_status"] == "PASS")
    require(set(receipt) == {"schema_version", "run_id", "run_attempt", "job_id", "workflow_id", "source_commit",
                            "report_sha256", "event", "conclusion"})
    require(type(receipt["schema_version"]) is int and receipt["schema_version"] == 1)
    require(all(type(receipt[k]) is int and 0 < receipt[k] <= 10**15 for k in
                ("run_id", "run_attempt", "job_id", "workflow_id")))
    require(receipt["run_id"] == proof["metrics"]["CI_RUN_ID"] and
            receipt["run_attempt"] == proof["metrics"]["CI_RUN_ATTEMPT"] and
            receipt["source_commit"] == proof["source_commit"] and receipt["event"] == "push" and
            proof["metrics"]["CI_EVENT_CODE"] == 1 and receipt["conclusion"] == "success" and
            receipt["report_sha256"] == g.sha256(g.serialize(proof)))
    return {"CI_PROOF_RUN_ID": receipt["run_id"], "CI_PROOF_RUN_ATTEMPT": receipt["run_attempt"],
            "CI_PROOF_JOB_ID": receipt["job_id"]}


def verify_docs(root):
    signature = "##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**"
    for path in ("README.md", "docs/GOGIT.md"):
        content = g.read_safe(root / path).decode("utf-8")
        require(content.rstrip().endswith(signature) and "\u2014" not in content)
        require(all(re.fullmatch(r"#{4,5} \*\*`.+`\*\*", line) for line in content.splitlines()
                    if line.startswith("#")))
    readme = g.read_safe(root / "README.md").decode("utf-8")
    require(readme.splitlines()[2].startswith("[![GITHUB]"))


def collect(root, head):
    reports = {}
    prior_source = None
    count = 0
    for step in HISTORY:
        report = g.historical_step(root, step)
        if prior_source:
            g.git(root, "merge-base", "--is-ancestor", prior_source, report["source_commit"])
        count += verify_source(root, report, head)
        reports[step] = report
        prior_source = report["source_commit"]
    require(g.previous_step(root, g.STEP_E) == reports[g.STEP_E])
    proof_raw = g.read_safe(root / PROOF)
    receipt_raw = g.read_safe(root / RECEIPT)
    proof, receipt = json.loads(proof_raw), json.loads(receipt_raw)
    require(g.serialize(proof) == proof_raw and receipt_bytes(receipt) == receipt_raw)
    run = verify_receipt(proof, receipt)
    g.git(root, "merge-base", "--is-ancestor", reports[g.STEP_E]["source_commit"], proof["source_commit"])
    proof_count = verify_source(root, proof, head, current=True)
    verify_docs(root)
    g.git(root, "check-ignore", "-q", "--", ".venv/")
    python_metrics, identity = python_env.collect(root, reports[g.STEP_C]["metrics"])
    require(identity == reports[g.STEP_D]["gpu_identity"])
    require(all(python_metrics[k] == reports[g.STEP_D]["metrics"][k] for k in python_env.METRICS))
    return validate({**python_metrics, **dict.fromkeys(FLAGS, 1), **run,
                     "HISTORY_REPORTS_VERIFIED": len(reports), "HISTORY_INPUT_HASHES_VERIFIED": count,
                     "CI_PROOF_INPUTS_VERIFIED": proof_count}), identity
