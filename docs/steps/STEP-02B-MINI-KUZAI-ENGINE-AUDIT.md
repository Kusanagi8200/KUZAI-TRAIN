#### **`KUZAI-TRAIN - STEP 02B / MINI-KUZAI ENGINE AUDIT`**

##### **`CORRECTED SCOPE - 2026-12-23`**

KUZAI-TRAIN is the technical training support layer for MINI-KUZAI, the independent from-scratch LLM research project. MINI-KUZAI owns its architecture, tokenizer, datasets, scientific protocol, authorization, objective, optimizer semantics, checkpoints and scientific interpretation. KUZAI-TRAIN will help qualify environments and resources, control execution, observe progress and verify artifacts, without replacing the scientific engine or assuming authority over it.

STEP 01F closure remains accepted. STEP 02A generic memory calculations remain immutable historical evidence; selecting third-party model candidates is superseded. No LoRA, QLoRA, external pretrained model selection or download is required for this corrected scope. A new approval would be required for any change of scope.

##### **`AUDIT EVIDENCE AND LIMITS`**

Public read-only source review pinned to [Mini-Kuzai commit 91ee77a](https://github.com/Kusanagi8200/Mini-Kuzai/commit/91ee77ab7b3443fbb0be1d220f578de2f2dc356f). [Source evidence manifest](STEP-02B-MINI-KUZAI-SOURCE-EVIDENCE.json) records 20 files, including public source, technical documentation and aggregate reports, with exact upstream Git blob identities and SHA-256 for retrieved bytes. The bytes were checked against the pinned tree during review; hosted CI validates the committed manifest, not the live external repository. No actual dataset, tokenizer data file, checkpoint, external-pool file or BLIND file was retrieved; no Mini-Kuzai module was imported or executed.

| Evidence | Observed behavior |
| --- | --- |
| [V62 trainer](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/phase03_v62_trainer.py) | Canonical historical persistent engine; verifies freezes and dependency fingerprints, builds streams and validation, deterministic quota sampler and LR schedule, manages locks, metrics and checkpoints. |
| [V60 model](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/phase03_v60_model.py) and [base model](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/phase03_model.py) | Native from-scratch architecture. Trainer expects 1,184,512 parameters, vocabulary 1,024 and context 2,048. |
| [Tokenizer](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/tokenizer_v56.py), [conversation](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/phase03_conversation.py), [segmentation](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/phase03_segmentation.py) | Native tokenization, conversation serialization and segment construction; not interchangeable with third-party tokenizers. |
| [V62 margin loss](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/mini_kuzai/phase03_v62_margin_loss.py) | Scientific EOS and boundary-aware loss; preserve unchanged. |
| [V62 CLI](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/tools/train_v62_margin.py) | Historical entry point with resume and verify-only options. Verify-only invokes runtime verification, checks CUDA/BF16 and reads frozen TRAIN/VALIDATION/full historical mixture, so it is NOT permitted as a metadata-only probe. Invoking CLI without verify-only may train. |
| [V81 launcher](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/tools/train_v81_v62_continuation.py) and [authorization builder](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/tools/phase03_v81_v62_continuation_authorization.py) | V81-specific guarded continuation; explicit execute switch, environment gate, frozen authorization and START receipt, bounded resume state; historical authorization must never be reused. |
| [V62 post-run GOGIT job](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/tools/run_v62_train_run_001_loop_job.py) | Post-run publication only; refuses absent/mismatched artifacts and active lock, does not implicitly resume training. |
| [V86 gate](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/tools/v86_scientific_gate.py), [runner](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/tools/v86_scientific_runner.py), [workflow documentation](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/docs/V86-CONTROLLED-SCIENTIFIC-WORKFLOW-001.md) | Separate controlled CPU reference-parity preparation lane; not a model trainer. Metadata gates, allowed data scope, independent replicas, no optimizer or checkpoint. |
| [Requirements](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/requirements.txt) and [public CPU CI](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/.github/workflows/ci-public-cpu-matrix.yml) | Python/PyTorch historical dependency clues and CPU test routing. Exact installed FHC2 runtime and dependency lock still require read-only verification; do not install from historical comments. |

##### **`HISTORICAL EXECUTION EVIDENCE - NOT NEW RESULTS`**

- [V81 GOGIT](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/reports/assistant-results/history/PHASE03-SMOLTALK-V81-CONTINUATION-TRAIN-001.txt): historical continuation resumed V62, reached 136 optimizer steps and 1,181,302 exposure tokens, passed and closed the authorized window. No BLIND access reported. This is not a new training authorization or a KUZAI-TRAIN run.
- [V86 aggregate FINAL](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/reports/assistant-results/history/PHASE03-SMOLTALK-V86-CONTROLLED-SCIENTIFIC-FINAL-001.json) and [publication receipt](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/automation/dev-flow/receipts/V86-final.json): controlled preparation parity passed on two hosted CPU replicas, with no training, checkpoint or BLIND access. Peak memory was unavailable and the operator accepted the reserve without rerunning. The committed scientific latest pointer is still [V84 aggregate review](https://github.com/Kusanagi8200/Mini-Kuzai/blob/91ee77ab7b3443fbb0be1d220f578de2f2dc356f/reports/assistant-results/latest.txt); do not change it.
- No live FHC2 runtime or GPU memory measurement was performed in this review.

##### **`ENGINE CHARACTERISTICS AND INTEGRATION RISKS`**

The V62 engine is tightly coupled to frozen repository paths and local artifacts. It requires CUDA and BF16, seeds CPU/CUDA/Python RNG, instantiates the native model, applies AdamW, token-normalized accumulated microbatches of eight, gradient clipping, validation and greedy probes. It stops on nonfinite loss or gradient norm, frozen token/step budget, mandatory milestone review, plateau or validation degradation. Its historical window of 145 steps / 1,181,664 tokens is not a future budget.

The engine writes a per-run exclusive lock, atomic JSON manifests/summary and append-only JSONL metrics with fsync; checkpoints include model, optimizer, sampler, scheduler and RNG states. Checkpoints use temporary-file replacement; the loader uses trusted PyTorch deserialization with weights_only=False and checks authorization and trainer fingerprints after loading. A future adapter must verify approved local checkpoint identity and integrity BEFORE any deserialization, preserve the native format and reject unknown or externally supplied checkpoints. Do not copy, open, rewrite or deserialize a checkpoint in STEP 02.

Per-run locking alone is not a GPU-wide admission control. FHC2 currently runs other services. Historical VRAM capacity is 8,151 MiB with only 1,667 MiB free at STEP 01C; after the planning reserve, the historic remainder was 643 MiB. This is not current availability. The engine is not portable to a CPU trainer by simple device substitution; CPU preparation/tests remain in GitHub Actions, with no local CPU fallback for governed scientific work.

##### **`RESPONSIBILITY BOUNDARY`**

| Capability | MINI-KUZAI remains authoritative | KUZAI-TRAIN proposed responsibility |
| --- | --- | --- |
| Scientific inputs and identity | Architecture, tokenizer, datasets, splits, loss and frozen protocol | Validate pinned metadata only; never choose or alter scientific inputs |
| Runtime | Native frozen trainer and authorized entry point | Read-only Python/CUDA/GPU compatibility and resource admission |
| Run state | Authorization, START receipt, hard budget, mandatory stop/review, checkpoint semantics | Fail-closed adapter requiring current approved scope; no direct historical CLI launch, automatic resume or implicit retry |
| Observability | Scientific metrics and review | Read-only progress/health projection, bounded resource telemetry, aggregate GOGIT |
| Storage | Run directories and checkpoint ownership | Capacity checks, trusted artifact identity, backup and verified recovery design |
| CPU work | Governed scientific inputs and protocols remain with MINI-KUZAI | GitHub-hosted synthetic engineering fixtures only |
| Integration | Scientific FINAL remains MINI-KUZAI responsibility | Later read-only KUZAI-AGENTS / KUZAI-MONITOR support; no publication or service control |

Keep production launcher, source and run artifacts in MINI-KUZAI. Do not move or duplicate its frozen trainer or create a separate model. The adapter contract is the next review, not yet implemented. It must support metadata-only default, fail-closed authorization, exact source revision and entry-point allowlist, no shell interpolation/arbitrary commands, exclusive device admission, explicit budgets, validated read-only telemetry, and denial for missing/stale/foreign permits, checkpoint mismatch, concurrent runs and any V87 start. Test with invented metadata fixtures in GitHub Actions, without invoking the real trainer.

##### **`REVISED ROADMAP`**

- STEP 02B: source audit and scope correction; source evidence and bounded CPU-only validation.
- STEP 02C: review and freeze the adapter interface and negative authorization cases; no real code execution from MINI-KUZAI.
- STEP 03: separately authorize read-only FHC2 runtime inventory (existing Mini-Kuzai venv, CUDA/BF16, live resource usage and storage). Do not install dependencies or restart services.
- STEP 04: implement isolated control-plane adapter with synthetic fixtures and CPU CI; no initialized model, dataset or checkpoint access.
- STEP 05: qualify read-only integration with KUZAI-AGENTS / KUZAI-MONITOR in isolation.
- STEP 06: any real run requires separate explicit MINI-KUZAI scientific authorization, START receipt, approved budget, source identity and stop/review conditions. No V87 is authorized.

##### **`GOGIT VALIDATION`**

The STEP 02B GOGIT audit verifies the pinned source-review manifest digest, previous STEP 02A historical evidence and synthetic guard tests on a GitHub-hosted CPU runner. No trainer import, dataset or checkpoint access, model download, dependency installation, GPU workload, service restart, training, Mini-Kuzai repository write or V87 start. A PASS demonstrates metadata and guard integrity only, not current runtime compatibility or a real training integration.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2027`**
