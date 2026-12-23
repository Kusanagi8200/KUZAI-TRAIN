"""CPU-only GitHub Actions audit. Builds a public report; never writes or pushes."""

import argparse
import json
import os
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT))
from tools import gogit as g

EVENTS = {"push": 1, "pull_request": 2, "workflow_dispatch": 3}


def environment(env, source, gpu_nodes_present, python_version):
    g.require(env.get("GITHUB_ACTIONS") == "true" and env.get("RUNNER_ENVIRONMENT") == "github-hosted",
              "NOT_GITHUB_HOSTED")
    g.require(env.get("RUNNER_OS") == "Linux" and env.get("RUNNER_ARCH") == "X64", "INVALID_RUNNER")
    g.require(env.get("GITHUB_REPOSITORY") == "Kusanagi8200/KUZAI-TRAIN" and
              env.get("GITHUB_JOB") == "cpu_ci", "WRONG_CI_REPOSITORY_OR_JOB")
    g.require(env.get("GITHUB_SHA") == source and g.HEX40.fullmatch(source), "CI_SOURCE_MISMATCH")
    g.require(env.get("CUDA_VISIBLE_DEVICES") == "" and env.get("HIP_VISIBLE_DEVICES") == "" and
              not gpu_nodes_present, "GPU_VISIBLE")
    g.require(python_version[:2] == (3, 12), "INVALID_PYTHON_VERSION")
    run, attempt = env.get("GITHUB_RUN_ID", ""), env.get("GITHUB_RUN_ATTEMPT", "")
    g.require(run.isascii() and run.isdigit() and attempt.isascii() and attempt.isdigit(), "INVALID_CI_RUN")
    event = env.get("GITHUB_EVENT_NAME")
    g.require(event in EVENTS, "INVALID_CI_EVENT")
    return {**dict.fromkeys(g.CI_FLAGS, 1), "CI_RUN_ID": int(run), "CI_RUN_ATTEMPT": int(attempt),
            "CI_EVENT_CODE": EVENTS[event], "CI_PYTHON_MAJOR": python_version[0],
            "CI_PYTHON_MINOR": python_version[1], "CI_PYTHON_PATCH": python_version[2],
            "CI_PACKAGE_INSTALL_STARTED": 0}


def run(root, step=g.STEP_E):
    g.require(g.git(root, "rev-parse", "--show-toplevel") == str(root), "WRONG_REPOSITORY")
    source = g.git(root, "rev-parse", "HEAD")
    g.require(not g.git(root, "status", "--porcelain"), "WORKTREE_NOT_CLEAN")
    data = environment(os.environ, source, bool(list(Path("/dev").glob("nvidia*"))) or
                       Path("/dev/kfd").exists(), tuple(sys.version_info[:3]))
    g.require(step in g.CI_STEPS, "INVALID_CI_STEP")
    previous = g.historical_step(root, {g.STEP_E: g.STEP_D, g.STEP_F_CI: g.STEP_E, g.STEP_02A: g.STEP_F, g.STEP_02B: g.STEP_02A, g.STEP_02C: g.STEP_02B, g.STEP_03: g.STEP_02C, g.STEP_04: g.STEP_03, g.STEP_04B: g.STEP_04, g.STEP_05A: g.STEP_04B, g.STEP_05B: g.STEP_05A, g.STEP_05C1: g.STEP_05B, g.STEP_05J: g.STEP_05C1}[step])
    g.git(root, "merge-base", "--is-ancestor", previous["source_commit"], source)
    study_data = None
    if step == g.STEP_02A:
        from tools import training_study
        study_data = training_study.collect(root, source)
    elif step == g.STEP_02B:
        from tools import mini_kuzai_audit
        study_data = mini_kuzai_audit.collect(root, source)
    elif step == g.STEP_02C:
        from tools import adapter_contract_audit
        study_data = adapter_contract_audit.collect(root, source)
    elif step == g.STEP_03:
        from tools import runtime_qualification
        study_data = runtime_qualification.collect(root, source)
    elif step == g.STEP_04:
        from tools import resource_telemetry_audit
        study_data = resource_telemetry_audit.collect(root, source)
    elif step == g.STEP_04B:
        from tools import sync_receipt_audit
        study_data = sync_receipt_audit.collect(root, source)
    elif step == g.STEP_05A:
        from tools import ecosystem_projection_audit
        study_data = ecosystem_projection_audit.collect(root, source)
    elif step == g.STEP_05B:
        from tools import ecosystem_binding_audit
        study_data = ecosystem_binding_audit.collect(root, source)
    elif step == g.STEP_05C1:
        from tools import group_sync_audit
        study_data = group_sync_audit.collect(root, source)
    elif step == g.STEP_05J:
        from tools import integration_qualification
        study_data = integration_qualification.collect(root, source)
    hashes, count, failed = g.selftest(root, step)
    g.require(g.git(root, "rev-parse", "HEAD") == source and
              not g.git(root, "status", "--porcelain"), "SOURCE_CHANGED")
    return g.build_ci_report(source, hashes, count, failed, data, step, study_data)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--final-proof", action="store_true")
    mode.add_argument("--training-study", action="store_true")
    mode.add_argument("--mini-kuzai-audit", action="store_true")
    mode.add_argument("--adapter-contract", action="store_true")
    mode.add_argument("--runtime-qualification", action="store_true")
    mode.add_argument("--resource-telemetry", action="store_true")
    mode.add_argument("--sync-receipt", action="store_true")
    mode.add_argument("--ecosystem-projection", action="store_true")
    mode.add_argument("--agents-binding", action="store_true")
    mode.add_argument("--group-sync", action="store_true")
    mode.add_argument("--integration-qualification", action="store_true")
    args = parser.parse_args()
    step = (g.STEP_05J if args.integration_qualification else g.STEP_05C1 if args.group_sync else g.STEP_05B if args.agents_binding else g.STEP_05A if args.ecosystem_projection else g.STEP_04B if args.sync_receipt else g.STEP_04 if args.resource_telemetry else g.STEP_03 if args.runtime_qualification else g.STEP_02C if args.adapter_contract else g.STEP_02B if args.mini_kuzai_audit
            else g.STEP_02A if args.training_study
            else g.STEP_F_CI if args.final_proof else g.STEP_E)
    try:
        report = run(ROOT, step)
        print(g.render(report).decode(), end="")
        print("GOGIT_JSON=" + json.dumps(report, sort_keys=True, separators=(",", ":"), ensure_ascii=True))
        print("GOGIT_SHA256=" + g.sha256(g.serialize(report)))
        return 0 if report["step_status"] == "PASS" else 1
    except Exception as error:
        code = str(error) if isinstance(error, g.GogitError) else "UNEXPECTED_FAILURE"
        print(g.MARKER)
        print("STEP_ID=" + step + "\nSTEP_STATUS=FAIL\nERROR_CODE=" + code)
        return 1


if __name__ == "__main__":
    sys.exit(main())
