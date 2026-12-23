"""KUZAI-TRAIN bounded technical GOGIT interface (standard library only)."""

import argparse
import datetime as dt
import fcntl
import hashlib
import io
import json
import os
from pathlib import Path
import re
import socket
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from tools import inventory as inventory_probe
from tools import python_env as python_probe

STEP = "KUZAI-TRAIN-01A-GOGIT-BOOTSTRAP-001"
STEP_B = "KUZAI-TRAIN-01B-LOCAL-INITIALIZATION-001"
STEP_C = "KUZAI-TRAIN-01C-READONLY-INVENTORY-001"
STEP_D = "KUZAI-TRAIN-01D-PYTHON-QUALIFICATION-001"
STEP_E = "KUZAI-TRAIN-01E-CPU-CI-001"
STEP_F = "KUZAI-TRAIN-01F-FINAL-AUDIT-001"
STEP_F_CI = "KUZAI-TRAIN-01F-CPU-CI-PROOF-001"
STEPS = (STEP, STEP_B, STEP_C, STEP_D, STEP_F)
STEP_02A = "KUZAI-TRAIN-02A-TRAINING-STRATEGY-STUDY-001"
STEP_02B = "KUZAI-TRAIN-02B-MINI-KUZAI-ENGINE-AUDIT-001"
STEP_02C = "KUZAI-TRAIN-02C-02-ADAPTER-CONTRACT-001"
STEP_03 = "KUZAI-TRAIN-03-RUNTIME-QUALIFICATION-001"
STEP_04 = "KUZAI-TRAIN-04-RESOURCE-TELEMETRY-CONTRACT-001"
STEP_04B = "KUZAI-TRAIN-04B-SYNC-RECEIPT-001"
STEP_05A = "KUZAI-TRAIN-05A-ECOSYSTEM-PROJECTION-001"
STEP_05B = "KUZAI-TRAIN-05B-AGENTS-BINDING-001"
STEP_05C1 = "KUZAI-TRAIN-05C-01-GROUP-SYNC-RECEIPT-001"
STEP_05J = 'KUZAI-TRAIN-05J-INTEGRATION-QUALIFICATION-001'
CI_STEPS = (STEP_E, STEP_F_CI, STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J)
MARKER = "##### SECTION RESULTS FOR ASSISTANT ######"
NEXT = "KUZAI-TRAIN-01B-LOCAL-INITIALIZATION"
NEXT_B = "KUZAI-TRAIN-01C-READONLY-INVENTORY"
NEXT_C = "KUZAI-TRAIN-01D-PYTHON-QUALIFICATION"
NEXT_D = "KUZAI-TRAIN-01E-CPU-CI"
NEXT_E = "KUZAI-TRAIN-01F-FINAL-AUDIT"
NEXT_F = "REVIEW_TRAINING_STRATEGY_AND_RESOURCE_BUDGET"
NEXT_02A = "REVIEW_TRAINING_STRATEGY_AND_SELECT_BASELINE"  # historical report contract
NEXT_02B = "REVIEW_MINI_KUZAI_ADAPTER_CONTRACT"
NEXT_02C = "REVIEW_READONLY_FHC2_RUNTIME_INVENTORY"
NEXT_03 = "REVIEW_RESOURCE_ADMISSION_AND_TELEMETRY_DESIGN"
NEXT_04 = "REVIEW_READONLY_ECOSYSTEM_INTEGRATION"
NEXT_04B = "REVIEW_READONLY_ECOSYSTEM_INTEGRATION"
NEXT_05A = "REVIEW_KUZAI_AGENTS_READONLY_BINDING"
NEXT_05B = "REVIEW_CONTROLLED_RUNTIME_BINDING_AND_DEPLOYMENT"
NEXT_05C1 = "SYNC_FHC2_GROUP_AND_REVIEW_DEPLOYMENT"
NEXT_05J = "REVIEW_TRAINING_PREPARATION"
FHC2_ROOT = Path("/root/GitHub-KUZAI-TRAIN/KUZAI-TRAIN")
B_CHECKS = ("HOST_PASS", "ROOT_PASS", "CHECKOUT_PATH_PASS", "REMOTE_SYNC_PRECHECK",
            "WORKTREE_CLEAN_PRECHECK", "PREVIOUS_GOGIT_PASS", "GIT_IDENTITY_PASS")
INPUTS = ("tools/gogit.py", "tests/test_gogit.py")
C_INPUTS = INPUTS + ("tools/inventory.py", "tests/test_inventory.py")
D_INPUTS = C_INPUTS + ("tools/python_env.py", "tests/test_python_env.py", ".gitignore")
E_INPUTS = D_INPUTS + ("tools/gogit_ci.py", "tests/test_ci.py", ".github/workflows/cpu-ci.yml")
F_CI_INPUTS = E_INPUTS + ("tools/final_audit.py", "tests/test_final_audit.py", "README.md", "docs/GOGIT.md")
F_INPUTS = F_CI_INPUTS + ("reports/ci/KUZAI-TRAIN-01F-CPU-CI-PROOF-001.json",
                          "reports/ci/KUZAI-TRAIN-01F-CPU-CI-PROOF-001.receipt.json")
STUDY_INPUTS = F_CI_INPUTS + ("tools/training_study.py", "tests/test_training_study.py",
                             "docs/steps/STEP-02A-TRAINING-STRATEGY-FEASIBILITY.md",
                             f"reports/assistant-results/history/{STEP_C}.json",
                             f"reports/assistant-results/history/{STEP_C}.txt",
                             f"reports/assistant-results/history/{STEP_F}.json",
                             f"reports/assistant-results/history/{STEP_F}.txt")
MINI_AUDIT_INPUTS = STUDY_INPUTS + ("tools/mini_kuzai_audit.py", "tests/test_mini_kuzai_audit.py",
                              "docs/steps/STEP-02B-MINI-KUZAI-ENGINE-AUDIT.md",
                              "docs/steps/STEP-02B-MINI-KUZAI-SOURCE-EVIDENCE.json",
                              f"reports/assistant-results/history/{STEP_02A}.json",
                              f"reports/assistant-results/history/{STEP_02A}.txt")
ADAPTER_CONTRACT_INPUTS = MINI_AUDIT_INPUTS + ("tools/adapter_contract.py",
                                  "tools/adapter_contract_audit.py", "tests/test_adapter_contract.py",
                                  "docs/steps/STEP-02C-02-MINI-KUZAI-ADAPTER-CONTRACT.md",
                                  f"reports/assistant-results/history/{STEP_02B}.json",
                                  f"reports/assistant-results/history/{STEP_02B}.txt")
RUNTIME_INPUTS = ADAPTER_CONTRACT_INPUTS + ("tools/runtime_qualification.py", "tests/test_runtime_qualification.py",
                                  "docs/steps/STEP-03-FHC2-RUNTIME-QUALIFICATION.md",
                                  "docs/steps/STEP-03-OPERATOR-EVIDENCE.json",
                                  f"reports/assistant-results/history/{STEP_02C}.json",
                                  f"reports/assistant-results/history/{STEP_02C}.txt")
RESOURCE_TELEMETRY_INPUTS = RUNTIME_INPUTS + ("tools/resource_telemetry.py", "tools/resource_telemetry_audit.py",
                                  "tests/test_resource_telemetry.py",
                                  "docs/steps/STEP-04-RESOURCE-TELEMETRY-CONTRACT.md",
                                  f"reports/assistant-results/history/{STEP_03}.json",
                                  f"reports/assistant-results/history/{STEP_03}.txt")
SYNC_RECEIPT_INPUTS = RESOURCE_TELEMETRY_INPUTS + ("tools/gogit_sync.py", "tools/sync_receipt_audit.py",
                                  "tests/test_sync_receipt.py", "docs/steps/STEP-04B-SYNC-RECEIPTS.md",
                                  f"reports/assistant-results/history/{STEP_04}.json",
                                  f"reports/assistant-results/history/{STEP_04}.txt")
ECOSYSTEM_INPUTS = SYNC_RECEIPT_INPUTS + ("tools/ecosystem_projection.py", "tools/ecosystem_projection_audit.py",
                                  "tests/test_ecosystem_projection.py",
                                  "docs/steps/STEP-05A-ECOSYSTEM-PROJECTION.md",
                                  "docs/steps/STEP-05A-AGENTS-SOURCE-EVIDENCE.json",
                                  f"reports/assistant-results/history/{STEP_04B}.json",
                                  f"reports/assistant-results/history/{STEP_04B}.txt",
                                  "reports/sync/history/KUZAI-TRAIN-SYNC-F46D7F573FA6AA2F323BDE5544BF5907B0DE2186.json",
                                  "reports/sync/history/KUZAI-TRAIN-SYNC-F46D7F573FA6AA2F323BDE5544BF5907B0DE2186.txt")
BINDING_INPUTS = ECOSYSTEM_INPUTS + ("tools/ecosystem_binding_audit.py", "tests/test_ecosystem_binding_audit.py",
                                  "docs/steps/STEP-05B-AGENTS-BINDING.md",
                                  "docs/steps/STEP-05B-AGENTS-BINDING-EVIDENCE.json",
                                  f"reports/assistant-results/history/{STEP_05A}.json",
                                  f"reports/assistant-results/history/{STEP_05A}.txt")
GROUP_SYNC_INPUTS = BINDING_INPUTS + ("tools/group_sync_audit.py", "docs/steps/STEP-05C-01-GROUP-SYNC-RECEIPT.md",
                                  f"reports/assistant-results/history/{STEP_05B}.json",
                                  f"reports/assistant-results/history/{STEP_05B}.txt")
INTEGRATION_INPUTS = GROUP_SYNC_INPUTS + (
    "tools/integration_qualification.py",
    "tests/test_integration_qualification.py",
    "docs/steps/STEP-05J-OPERATOR-EVIDENCE.json",
    f"reports/assistant-results/history/{STEP_05C1}.json",
    f"reports/assistant-results/history/{STEP_05C1}.txt")
STEP_INPUTS = {STEP: INPUTS, STEP_B: INPUTS, STEP_C: C_INPUTS, STEP_D: D_INPUTS, STEP_E: E_INPUTS,
               STEP_F_CI: F_CI_INPUTS, STEP_F: F_INPUTS, STEP_02A: STUDY_INPUTS, STEP_02B: MINI_AUDIT_INPUTS, STEP_02C: ADAPTER_CONTRACT_INPUTS, STEP_03: RUNTIME_INPUTS, STEP_04: RESOURCE_TELEMETRY_INPUTS, STEP_04B: SYNC_RECEIPT_INPUTS, STEP_05A: ECOSYSTEM_INPUTS, STEP_05B: BINDING_INPUTS, STEP_05C1: GROUP_SYNC_INPUTS, STEP_05J: INTEGRATION_INPUTS}
SCOPES = {STEP: "LOCAL_REPOSITORY", STEP_B: "FHC2_LOCAL_INITIALIZATION",
          STEP_C: "FHC2_READONLY_INVENTORY", STEP_D: "FHC2_PYTHON_QUALIFICATION", STEP_F: "FHC2_FOUNDATION_FINAL_AUDIT"}
NEXT_ACTIONS = {STEP: NEXT, STEP_B: NEXT_B, STEP_C: NEXT_C, STEP_D: NEXT_D, STEP_E: NEXT_E, STEP_F: NEXT_F, STEP_02A: NEXT_02A, STEP_02B: NEXT_02B, STEP_02C: NEXT_02C, STEP_03: NEXT_03, STEP_04: NEXT_04, STEP_04B: NEXT_04B, STEP_05A: NEXT_05A, STEP_05B: NEXT_05B, STEP_05C1: NEXT_05C1, STEP_05J: NEXT_05J}
CI_FLAGS = ("CI_GITHUB_HOSTED_PASS", "CI_LINUX_PASS", "CI_CPU_ONLY_PASS", "CI_REPOSITORY_PASS",
            "CI_SOURCE_MATCH_PASS", "CI_WORKTREE_CLEAN_PASS", "PREVIOUS_GOGIT_PASS")
CI_FIELDS = CI_FLAGS + ("CI_RUN_ID", "CI_RUN_ATTEMPT", "CI_EVENT_CODE", "CI_PYTHON_MAJOR",
                        "CI_PYTHON_MINOR", "CI_PYTHON_PATCH", "CI_PACKAGE_INSTALL_STARTED")
REMOTES = {
    "https://github.com/Kusanagi8200/KUZAI-TRAIN.git",
    "git@github.com:Kusanagi8200/KUZAI-TRAIN.git",
    "ssh://git@github.com/Kusanagi8200/KUZAI-TRAIN.git",
}
BACKUPS = Path("/root/KUZAI-TRAIN-backups/gogit")
HEX40 = re.compile(r"[0-9a-f]{40}")
HEX64 = re.compile(r"[0-9a-f]{64}")
STEP_NAME = re.compile(r"KUZAI-TRAIN-[0-9A-Z-]{1,90}")


class GogitError(RuntimeError):
    pass


def require(condition, code):
    if not condition:
        raise GogitError(code)


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def timestamp():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")


def git(root, *args):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", GIT_OPTIONAL_LOCKS="0")
    result = subprocess.run(["git", *args], cwd=root, env=env,
                            capture_output=True, text=True, timeout=60)
    require(result.returncode == 0, "GIT_COMMAND_FAILED")
    return result.stdout.strip()


def ensure_path(path):
    require(path.is_absolute() and path.resolve() == path,
            "UNSAFE_PATH")


def clean_repo(root):
    require(git(root, "rev-parse", "--show-toplevel") == str(root), "WRONG_REPOSITORY")
    require(git(root, "branch", "--show-current") == "main", "WRONG_BRANCH")
    require(not git(root, "status", "--porcelain"), "WORKTREE_NOT_CLEAN")
    source = git(root, "rev-parse", "HEAD")
    require(HEX40.fullmatch(source), "INVALID_SOURCE_COMMIT")
    return source


def synchronized(root):
    source = clean_repo(root)
    require(git(root, "remote", "get-url", "--all", "origin") in REMOTES,
            "WRONG_REMOTE")
    require(git(root, "remote", "get-url", "--push", "--all", "origin") in REMOTES,
            "WRONG_PUSH_REMOTE")
    require(git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main")
            == source + "\trefs/heads/main", "REMOTE_NOT_SYNCHRONIZED")
    return source


def input_hashes(root, step=STEP):
    hashes = {}
    for name in STEP_INPUTS[step]:
        path = root / name
        ensure_path(path)
        require(path.is_file(), "MISSING_AUDIT_INPUT")
        git(root, "ls-files", "--error-unmatch", "--", name)
        require(git(root, "hash-object", "--no-filters", "--", name) ==
                git(root, "rev-parse", "HEAD:" + name), "AUDIT_INPUT_NOT_COMMITTED")
        hashes[name] = sha256(path.read_bytes())
    return hashes


def build_report(source, hashes, tests_run, tests_failed, execution_scope, step=STEP, checks=None,
                 inventory_data=None, gpu_identity=None):
    require(step in STEPS, "INVALID_STEP")
    require(isinstance(source, str) and HEX40.fullmatch(source), "INVALID_SOURCE_COMMIT")
    require(set(hashes) == set(STEP_INPUTS[step]) and all(isinstance(v, str) and HEX64.fullmatch(v)
            for v in hashes.values()), "INVALID_INPUT_HASHES")
    require(type(tests_run) is int and type(tests_failed) is int and
            1 <= tests_run <= 1000 and 0 <= tests_failed <= tests_run, "INVALID_TEST_COUNTS")
    if step == STEP:
        require(execution_scope in ("ISOLATED_DEVELOPMENT", "LOCAL_REPOSITORY") and checks is None,
                "INVALID_SCOPE")
    else:
        require(execution_scope == SCOPES[step], "INVALID_SCOPE")
        require(isinstance(checks, dict) and set(checks) == set(B_CHECKS) and
                all(type(v) is int and v == 1 for v in checks.values()), "INVALID_INITIALIZATION_CHECKS")
    passed = tests_failed == 0
    metrics = {"SELFTEST_RUN": tests_run, "SELFTEST_FAIL": tests_failed,
               "SELFTEST_PASS": int(passed), "TRAINING_AUTHORIZED": 0,
               "TRAINING_STARTED": 0, "BLIND_ACCESS": 0,
               "MODEL_DOWNLOAD_STARTED": 0, "SERVICE_RESTARTED": 0}
    if step != STEP:
        metrics.update(checks)
    if step == STEP_C:
        metrics.update(inventory_probe.validate(inventory_data))
        metrics["INVENTORY_PASS"] = int(passed)
        require(gpu_identity is None, "UNEXPECTED_GPU_IDENTITY")
    elif step == STEP_D:
        metrics.update(python_probe.validate(inventory_data))
        metrics["PYTHON_QUALIFICATION_PASS"] = int(passed)
    elif step == STEP_F:
        from tools import final_audit
        metrics.update(final_audit.validate(inventory_data))
        metrics["FOUNDATION_PASS"] = int(passed)
    else:
        require(inventory_data is None and gpu_identity is None, "UNEXPECTED_INVENTORY_DATA")
    report = {
        "schema_version": 1,
        "project": "KUZAI-TRAIN",
        "step_id": step,
        "step_status": "PASS" if passed else "FAIL",
        "next_action": NEXT_ACTIONS[step] if passed else "REVIEW_GOGIT_SELFTEST_FAILURE",
        "source_commit": source,
        "producer_sha256": hashes[INPUTS[0]],
        "input_sha256": hashes,
        "execution_scope": execution_scope,
        "metrics": metrics,
    }
    if step in (STEP_D, STEP_F):
        report["gpu_identity"] = python_probe.validate_identity(gpu_identity)
    return report


def serialize(report):
    return (json.dumps(report, indent=2, sort_keys=True, ensure_ascii=True) + "\n").encode()


def build_ci_report(source, hashes, tests_run, tests_failed, data, step=STEP_E, study_data=None):
    require(step in CI_STEPS, "INVALID_CI_STEP")
    require(isinstance(source, str) and HEX40.fullmatch(source), "INVALID_SOURCE_COMMIT")
    require(set(hashes) == set(STEP_INPUTS[step]) and all(isinstance(v, str) and HEX64.fullmatch(v)
            for v in hashes.values()), "INVALID_INPUT_HASHES")
    require(type(tests_run) is int and type(tests_failed) is int and
            1 <= tests_run <= 1000 and 0 <= tests_failed <= tests_run, "INVALID_TEST_COUNTS")
    require(isinstance(data, dict) and set(data) == set(CI_FIELDS) and
            all(type(v) is int for v in data.values()), "INVALID_CI_FIELDS")
    require(all(data[name] == 1 for name in CI_FLAGS), "INVALID_CI_FLAGS")
    require(0 < data["CI_RUN_ID"] <= 10**15 and 0 < data["CI_RUN_ATTEMPT"] <= 1000 and
            data["CI_EVENT_CODE"] in (1, 2, 3), "INVALID_CI_RUN")
    require(data["CI_PYTHON_MAJOR"] == 3 and data["CI_PYTHON_MINOR"] == 12 and
            0 <= data["CI_PYTHON_PATCH"] <= 999 and data["CI_PACKAGE_INSTALL_STARTED"] == 0,
            "INVALID_CI_RUNTIME")
    passed = tests_failed == 0
    extra = {}
    if step == STEP_02A:
        from tools import training_study
        extra = {**training_study.validate(study_data), "STUDY_PASS": int(passed)}
    elif step == STEP_02B:
        from tools import mini_kuzai_audit
        extra = {**mini_kuzai_audit.validate(study_data), "MINI_KUZAI_AUDIT_PASS": int(passed)}
    elif step == STEP_02C:
        from tools import adapter_contract_audit
        extra = {**adapter_contract_audit.validate(study_data), "ADAPTER_CONTRACT_PASS": int(passed)}
    elif step == STEP_03:
        from tools import runtime_qualification
        extra = {**runtime_qualification.validate(study_data), "RUNTIME_QUALIFICATION_PASS": int(passed)}
    elif step == STEP_04:
        from tools import resource_telemetry_audit
        extra = {**resource_telemetry_audit.validate(study_data), "RESOURCE_TELEMETRY_CONTRACT_PASS": int(passed)}
    elif step == STEP_04B:
        from tools import sync_receipt_audit
        extra = {**sync_receipt_audit.validate(study_data), "SYNC_RECEIPT_CONTRACT_PASS": int(passed)}
    elif step == STEP_05A:
        from tools import ecosystem_projection_audit
        extra = {**ecosystem_projection_audit.validate(study_data), "ECOSYSTEM_PROJECTION_PASS": int(passed)}
    elif step == STEP_05B:
        from tools import ecosystem_binding_audit
        extra = {**ecosystem_binding_audit.validate(study_data), "AGENTS_BINDING_PASS": int(passed)}
    elif step == STEP_05C1:
        from tools import group_sync_audit
        extra = {**group_sync_audit.validate(study_data), "GROUP_SYNC_CONTRACT_PASS": int(passed)}
    elif step == STEP_05J:
        from tools import integration_qualification
        extra = {**integration_qualification.validate(study_data),
                 "INTEGRATION_QUALIFICATION_PASS": int(passed)}
    else:
        require(study_data is None, "UNEXPECTED_STUDY_DATA")
    return {"schema_version": 1, "project": "KUZAI-TRAIN", "step_id": step,
            "step_status": "PASS" if passed else "FAIL", "execution_scope": "GITHUB_ACTIONS_CPU_CI",
            "source_commit": source, "producer_sha256": hashes["tools/gogit_ci.py"],
            "input_sha256": hashes, "next_action": ({STEP_02A: NEXT_02A, STEP_02B: NEXT_02B, STEP_02C: NEXT_02C, STEP_03: NEXT_03, STEP_04: NEXT_04, STEP_04B: NEXT_04B, STEP_05A: NEXT_05A, STEP_05B: NEXT_05B, STEP_05C1: NEXT_05C1, STEP_05J: NEXT_05J}.get(step, NEXT_E)) if passed else "REVIEW_CPU_CI_FAILURE",
            "metrics": {**data, **extra, "SELFTEST_RUN": tests_run, "SELFTEST_FAIL": tests_failed,
                        "SELFTEST_PASS": int(passed), "CI_PASS": int(passed), "TRAINING_AUTHORIZED": 0,
                        "TRAINING_STARTED": 0, "BLIND_ACCESS": 0, "MODEL_DOWNLOAD_STARTED": 0,
                        "SERVICE_RESTARTED": 0}}


def render(report):
    lines = [MARKER, "STEP_ID=" + report["step_id"], "STEP_STATUS=" + report["step_status"],
             "SOURCE_COMMIT=" + report["source_commit"], "EXECUTION_SCOPE=" + report["execution_scope"]]
    lines += [f"{name}={value}" for name, value in sorted(report["metrics"].items())]
    if report["step_id"] in (STEP_D, STEP_F):
        identity = python_probe.validate_identity(report["gpu_identity"])
        lines += ["GPU_MODEL=" + identity["model"], "GPU_PCI_DEVICE_ID=" + identity["pci_device_id"]]
    lines.append("NEXT_ACTION=" + report["next_action"])
    return ("\n".join(lines) + "\n").encode()


def read_safe(path):
    ensure_path(path)
    require(path.is_file(), "EXPECTED_FILE_MISSING")
    return path.read_bytes()


def exclusive_write(path, data):
    ensure_path(path)
    with path.open("xb") as stream:
        stream.write(data)
        stream.flush()
        os.fsync(stream.fileno())


def replace_atomic(path, data):
    ensure_path(path)
    fd, temp = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            os.fsync(stream.fileno())
        os.chmod(temp, 0o644)
        os.replace(temp, path)
    finally:
        if os.path.exists(temp):
            os.unlink(temp)


def backup_latest(latest, history, backup_root):
    ensure_path(backup_root)
    for path in latest:
        ensure_path(path)
    present = [path.exists() for path in latest]
    require(all(present) or not any(present), "INCOMPLETE_LATEST_PAIR")
    if not any(present):
        return None
    data = [read_safe(path) for path in latest]
    prior = json.loads(data[0])
    step = prior["step_id"]
    require(isinstance(step, str) and STEP_NAME.fullmatch(step), "INVALID_HISTORY_STEP")
    for path, content in zip((history / (step + ".json"), history / (step + ".txt")), data):
        require(read_safe(path) == content, "LATEST_HISTORY_MISMATCH")
    backup_root.mkdir(parents=True, exist_ok=True, mode=0o700)
    folder = Path(tempfile.mkdtemp(prefix=timestamp() + "-", dir=backup_root))
    for path, content in zip(latest, data):
        exclusive_write(folder / path.name, content)
    manifest = "".join(f"{sha256(content)}  {path.name}\n" for path, content in zip(latest, data)).encode()
    exclusive_write(folder / "SHA256SUMS", manifest)
    for path, content in zip(latest, data):
        require(sha256(read_safe(folder / path.name)) == sha256(content), "BACKUP_INTEGRITY_FAILED")
    require(read_safe(folder / "SHA256SUMS") == manifest, "BACKUP_MANIFEST_FAILED")
    return folder


def validate_report(report):
    step = report["step_id"]
    if step in CI_STEPS:
        data = {name: report["metrics"].get(name) for name in CI_FIELDS}
        study_data = None
        if step == STEP_02A:
            from tools import training_study
            study_data = {name: report["metrics"].get(name) for name in training_study.METRICS}
        elif step == STEP_02B:
            from tools import mini_kuzai_audit
            study_data = {name: report["metrics"].get(name) for name in mini_kuzai_audit.METRICS}
        elif step == STEP_02C:
            from tools import adapter_contract_audit
            study_data = {name: report["metrics"].get(name) for name in adapter_contract_audit.METRICS}
        elif step == STEP_03:
            from tools import runtime_qualification
            study_data = {name: report["metrics"].get(name) for name in runtime_qualification.METRICS}
        elif step == STEP_04:
            from tools import resource_telemetry_audit
            study_data = {name: report["metrics"].get(name) for name in resource_telemetry_audit.METRICS}
        elif step == STEP_04B:
            from tools import sync_receipt_audit
            study_data = {name: report["metrics"].get(name) for name in sync_receipt_audit.METRICS}
        elif step == STEP_05A:
            from tools import ecosystem_projection_audit
            study_data = {name: report["metrics"].get(name) for name in ecosystem_projection_audit.METRICS}
        elif step == STEP_05B:
            from tools import ecosystem_binding_audit
            study_data = {name: report["metrics"].get(name) for name in ecosystem_binding_audit.METRICS}
        elif step == STEP_05C1:
            from tools import group_sync_audit
            study_data = {name: report["metrics"].get(name) for name in group_sync_audit.METRICS}
        elif step == STEP_05J:
            from tools import integration_qualification
            study_data = {name: report["metrics"].get(name)
                          for name in integration_qualification.METRICS}
        require(report == build_ci_report(report["source_commit"], report["input_sha256"],
                report["metrics"]["SELFTEST_RUN"], report["metrics"]["SELFTEST_FAIL"], data, step, study_data),
                "REPORT_NOT_ALLOWLISTED")
        return
    checks = {name: report["metrics"].get(name) for name in B_CHECKS} if step != STEP else None
    data = {name: report["metrics"].get(name) for name in inventory_probe.MAX} if step == STEP_C else None
    identity = None
    if step == STEP_D:
        data = {name: report["metrics"].get(name) for name in python_probe.METRICS}
        identity = report.get("gpu_identity")
    if step == STEP_F:
        from tools import final_audit
        data = {name: report["metrics"].get(name) for name in final_audit.METRICS}
        identity = report.get("gpu_identity")
    require(report == build_report(report["source_commit"], report["input_sha256"],
            report["metrics"]["SELFTEST_RUN"], report["metrics"]["SELFTEST_FAIL"],
            report["execution_scope"], step, checks, data, identity), "REPORT_NOT_ALLOWLISTED")


def store_report(root, report, backup_root):
    validate_report(report)
    require(report["step_status"] == "PASS", "FAILED_REPORT_NOT_PUBLISHABLE")
    reports = root / "reports" / "assistant-results"
    history = reports / "history"
    ensure_path(history)
    history.mkdir(parents=True, exist_ok=True)
    step = report["step_id"]
    paths = (history / (step + ".json"), history / (step + ".txt"),
             reports / "latest.json", reports / "latest.txt")
    for path in paths:
        ensure_path(path)
    require(not paths[0].exists() and not paths[1].exists(), "HISTORY_ALREADY_EXISTS")
    backup_latest(paths[2:], history, backup_root)
    data = (serialize(report), render(report))
    for path, content in zip(paths[:2], data):
        exclusive_write(path, content)
    for path, content in zip(paths[2:], data):
        replace_atomic(path, content)
    for path, content in zip(paths, data + data):
        require(read_safe(path) == content, "REPORT_INTEGRITY_FAILED")
    return sorted(str(path.relative_to(root)) for path in paths)


def selftest(root, step=STEP):
    hashes = input_hashes(root, step)
    suite = unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_gogit.py")
    if step in (STEP_C, STEP_D, STEP_E, STEP_F_CI, STEP_F, STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_inventory.py")])
    if step in (STEP_D, STEP_E, STEP_F_CI, STEP_F, STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_python_env.py")])
    if step in (STEP_E, STEP_F_CI, STEP_F, STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_ci.py")])
    if step in (STEP_F_CI, STEP_F, STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_final_audit.py")])
    if step in (STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_training_study.py")])
    if step in (STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_mini_kuzai_audit.py")])
    if step in (STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_adapter_contract.py")])
    if step in (STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_runtime_qualification.py")])
    if step in (STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_resource_telemetry.py")])
    if step in (STEP_04B, STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_sync_receipt.py")])
    if step in (STEP_05A, STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_ecosystem_projection.py")])
    if step in (STEP_05B, STEP_05C1, STEP_05J):
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(str(root / "tests"), pattern="test_ecosystem_binding_audit.py")])
    if step == STEP_05J:
        suite = unittest.TestSuite([suite, unittest.defaultTestLoader.discover(
            str(root / "tests"), pattern="test_integration_qualification.py")])
    result = unittest.TextTestRunner(stream=io.StringIO()).run(suite)
    require(result.testsRun > 0 and not result.skipped and not result.expectedFailures
            and not result.unexpectedSuccesses, "INVALID_SELFTEST_RESULT")
    require(input_hashes(root, step) == hashes, "AUDIT_INPUT_CHANGED")
    return hashes, result.testsRun, len(result.failures) + len(result.errors)


def require_fhc2():
    require(os.geteuid() == 0, "ROOT_REQUIRED_FOR_PUBLICATION")
    require(socket.gethostname().split(".", 1)[0] == "fhc2", "WRONG_PUBLICATION_HOST")


def historical_step(root, prior_step):
    require(prior_step in (*STEPS, STEP_E, STEP_02A, STEP_02B, STEP_02C, STEP_03, STEP_04, STEP_04B, STEP_05A, STEP_05B, STEP_05C1), "INVALID_PREVIOUS_STEP")
    reports = root / "reports" / "assistant-results"
    history = reports / "history"
    raw = read_safe(history / (prior_step + ".json"))
    txt = read_safe(history / (prior_step + ".txt"))
    prior = json.loads(raw)
    validate_report(prior)
    require(prior["step_id"] == prior_step and prior["step_status"] == "PASS" and
            prior["next_action"] == NEXT_ACTIONS[prior_step] and serialize(prior) == raw and render(prior) == txt,
            "PREVIOUS_STEP_NOT_ACCEPTED")
    return prior


def previous_step(root, prior_step=STEP):
    prior = historical_step(root, prior_step)
    reports = root / "reports" / "assistant-results"
    require(read_safe(reports / "latest.json") == serialize(prior) and
            read_safe(reports / "latest.txt") == render(prior), "PREVIOUS_STEP_NOT_LATEST")
    return prior


def initialization_preflight(root, prior_step=STEP):
    require_fhc2()
    ensure_path(root)
    require(root == FHC2_ROOT, "WRONG_CHECKOUT_PATH")
    source = synchronized(root)
    git(root, "var", "GIT_AUTHOR_IDENT")
    git(root, "var", "GIT_COMMITTER_IDENT")
    prior = previous_step(root, prior_step)
    git(root, "merge-base", "--is-ancestor", prior["source_commit"], source)
    return source, dict.fromkeys(B_CHECKS, 1)


def run_check(root, step=STEP):
    require(step in STEPS, "INVALID_STEP")
    if step != STEP:
        prior_step = {STEP_B: STEP, STEP_C: STEP_B, STEP_D: STEP_C, STEP_F: STEP_E}[step]
        source, checks = initialization_preflight(root, prior_step)
    else:
        source, checks = clean_repo(root), None
    hashes, count, failed = selftest(root, step)
    data = None
    identity = None
    if step == STEP_C:
        require(failed == 0, "INVENTORY_SELFTEST_FAILED")
        try:
            data = inventory_probe.collect(root)
        except (ValueError, OSError, subprocess.SubprocessError):
            raise GogitError("INVENTORY_QUERY_FAILED") from None
    if step == STEP_D:
        require(failed == 0, "PYTHON_QUALIFICATION_SELFTEST_FAILED")
        git(root, "check-ignore", "-q", "--", ".venv/")
        prior = previous_step(root, STEP_C)
        try:
            data, identity = python_probe.collect(root, prior["metrics"])
        except (ValueError, OSError, subprocess.SubprocessError):
            raise GogitError("PYTHON_OR_GPU_QUALIFICATION_FAILED") from None
    if step == STEP_F:
        require(failed == 0, "FINAL_AUDIT_SELFTEST_FAILED")
        from tools import final_audit
        try:
            data, identity = final_audit.collect(root, source)
        except (ValueError, OSError, subprocess.SubprocessError):
            raise GogitError("FOUNDATION_EVIDENCE_OR_RUNTIME_FAILED") from None
    after = synchronized(root) if step != STEP else clean_repo(root)
    require(after == source, "SOURCE_CHANGED")
    return build_report(source, hashes, count, failed, SCOPES[step], step, checks, data, identity)


def publish(root, step=STEP):
    require(step in STEPS, "INVALID_STEP")
    require_fhc2()
    if step != STEP:
        ensure_path(root)
        require(root == FHC2_ROOT, "WRONG_CHECKOUT_PATH")
    source = synchronized(root)
    git_dir = Path(git(root, "rev-parse", "--absolute-git-dir"))
    ensure_path(git_dir)
    require(git_dir == root / ".git", "UNSUPPORTED_GIT_LAYOUT")
    lock = git_dir / "gogit.lock"
    ensure_path(lock)
    with lock.open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        require(synchronized(root) == source, "SOURCE_CHANGED")
        report = run_check(root, step)
        require(report["source_commit"] == source, "SOURCE_CHANGED")
        require(synchronized(root) == source, "SOURCE_CHANGED")
        paths = store_report(root, report, BACKUPS)
        git(root, "add", "--", *paths)
        require(sorted(git(root, "diff", "--cached", "--name-only").splitlines()) == paths,
                "UNEXPECTED_STAGED_CONTENT")
        git(root, "diff", "--cached", "--check")
        require(not git(root, "diff", "--name-only") and
                not git(root, "ls-files", "--others", "--exclude-standard"), "UNEXPECTED_LOCAL_CHANGES")
        git(root, "commit", "-m", "gogit: " + step)
        committed = clean_repo(root)
        require(git(root, "rev-parse", "HEAD^") == source, "UNEXPECTED_COMMIT_PARENT")
        require(git(root, "ls-remote", "--exit-code", "origin", "refs/heads/main")
                == source + "\trefs/heads/main", "REMOTE_MOVED_BEFORE_PUSH")
        git(root, "push", "origin", "HEAD:refs/heads/main")
        require(synchronized(root) == committed, "POST_PUSH_VERIFICATION_FAILED")
        return report, committed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--step", choices=STEPS, required=True)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="read-only technical self-test")
    mode.add_argument("--publish", action="store_true", help="explicitly authorized Git publication")
    args = parser.parse_args()
    try:
        if args.publish:
            report, commit = publish(ROOT, args.step)
            print(render(report).decode(), end="")
            print("BACKUP_INTEGRITY=PASS\nPUBLICATION_STATUS=PASS\nREMOTE_SYNC=PASS\nWORKTREE=CLEAN\nCOMMIT=" + commit)
        else:
            report = run_check(ROOT, args.step)
            print(render(report).decode(), end="")
        return 0 if report["step_status"] == "PASS" else 1
    except Exception as error:
        # Never publish raw exception strings, credentials, command output or paths.
        print(MARKER)
        code = str(error) if isinstance(error, GogitError) else "UNEXPECTED_FAILURE"
        print("STEP_ID=" + args.step + "\nSTEP_STATUS=FAIL\nERROR_CODE=" + code +
              "\nNEXT_ACTION=REVIEW_LOCAL_FAILURE")
        return 1


if __name__ == "__main__":
    sys.exit(main())
