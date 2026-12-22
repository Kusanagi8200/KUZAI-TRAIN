#### **`KUZAI-TRAIN`**

[![GITHUB](https://img.shields.io/badge/GITHUB-555555?style=flat-square&logo=github&logoColor=white)](https://github.com/Kusanagi8200/KUZAI-TRAIN)&#8202;![KUZAI-TRAIN](https://img.shields.io/badge/KUZAI--TRAIN-FFFFFF?style=flat-square)&#8202;![LOCAL AI](https://img.shields.io/badge/LOCAL%20AI-555555?style=flat-square)&#8202;![LLM TRAINING](https://img.shields.io/badge/LLM%20TRAINING-555555?style=flat-square)&#8202;![RESEARCH](https://img.shields.io/badge/RESEARCH-555555?style=flat-square)&#8202;![STATUS](https://img.shields.io/badge/STATUS-PLANNING-DFB317?style=flat-square)


##### **`BUILD LOCAL. KEEP CONTROL. OWN THE STACK.`**

#### **`PROJECT OVERVIEW`**

KUZAI-TRAIN is a new research and engineering initiative within THE KUZ NETWORK, dedicated to exploring controlled, reproducible language-model training within a self-managed AI ecosystem.

The initial objective is to define an independent training environment, document its experimental methodology and qualify the tools needed to prepare, execute and evaluate future training runs. The technical scope described below is a provisional roadmap, not an implemented system or a commitment to a specific model architecture.

#### **`CURRENT STATUS - 2026-12-22`**

| Component | State |
| --- | --- |
| GitHub repository | Created |
| Project documentation | STEP 01 closed; STEP 02A PASS (45/45 hosted CPU tests) |
| Model, tokenizer and training strategy | Comparative study; no selection yet |
| Dataset selection and license review | To be defined |
| Runtime and hardware qualification | FHC2 inventory and isolated Python venv verified; ML/CUDA runtime not yet qualified |
| Training pipeline | Not yet implemented |
| Training execution | Not started or authorized |
| Scientific results | None claimed for KUZAI-TRAIN |

#### **`PROJECT OBJECTIVES`**

- Establish a transparent, controlled environment for language-model training experiments.
- Define dataset provenance, quality requirements, versioning and reproducible preprocessing.
- Evaluate suitable model architectures, tokenizers and training strategies before selecting them.
- Qualify local hardware, CPU/GPU resource consumption, checkpoint management and recovery.
- Establish measurable evaluation protocols, traceable experiment reports and reproducibility controls.
- Preserve local control of data, models and execution, with explicit gates before compute-intensive operations.

#### **`PROVISIONAL TECHNICAL ARCHITECTURE`**

| Layer | Proposed role |
| --- | --- |
| Data preparation | Inventory, licensing, filtering, deduplication and isolated dataset splits |
| Training configuration | Versioned model, tokenizer, optimizer, seeds and compute budget |
| Local execution | Candidate Python/PyTorch environment; CPU and CUDA support subject to qualification |
| Evaluation | Loss, reproducibility, resource telemetry and controlled model diagnostics |
| Artifact management | Versioned configurations, immutable checkpoints, manifests and SHA-256 integrity |
| CI and reporting | GitHub Actions for authorized CPU tests and GOGIT-style evidence reports |
| Local integration | Potential read-only integration with KUZAI-AGENTS and KUZAI-MONITOR after qualification |

FHC2 is the qualified local target. No ML dependency, service allocation or model choice is frozen at this stage.

#### **`FHC2 - VERIFIED TECHNICAL BASELINE`**

| Resource | Validated baseline |
| --- | --- |
| CPU | Intel Core i9-13900H, 14 physical cores / 20 logical threads |
| RAM | 31,776 MiB total |
| Storage | 936 GiB total; 830 GiB free at STEP 01C |
| GPU | NVIDIA GeForce RTX 5060 Laptop GPU (PCI 0x2D1910DE) |
| VRAM | 8,151 MiB total; 1,667 MiB free at STEP 01C (historical snapshot) |
| Python | Dedicated .venv, Python 3.12.3, pip 24.0 |
| PyTorch / CUDA runtime | PyTorch absent from .venv at closure; runtime not qualified |

#### **`STEP 02A - TRAINING STRATEGY STUDY`**

[Comparative feasibility study](docs/steps/STEP-02A-TRAINING-STRATEGY-FEASIBILITY.md) compares small from-scratch models, conventional full fine-tuning, LoRA and QLoRA across seven parameter scales. The deterministic CPU calculation uses committed FHC2 evidence; it does not measure live availability, train a model or install an ML runtime. [Immutable STEP 02A GOGIT report](reports/assistant-results/history/KUZAI-TRAIN-02A-TRAINING-STRATEGY-STUDY-001.txt) confirms PASS with 45/45 tests, seven parameter scales and no training. The original source-commit hashes remain historical evidence. Baseline selection, dependency qualification and any pilot require separate approval.

#### **`PROVISIONAL ROADMAP`**

| Milestone | Objective | Status |
| --- | --- | --- |
| 01 - Project foundation | Define scope, constraints, repository structure and workflow policy | Closed - STEP 01F PASS |
| 02 - Technical feasibility | Compare training options and select a baseline | STEP 02A PASS; STEP 02B selection pending |
| 03 - Data governance | Establish provenance, license checks, immutable manifests and split isolation | Planned |
| 04 - Pipeline qualification | Implement and test preprocessing, configuration, training and evaluation components without a real training run | Planned |
| 05 - Controlled pilot | Execute only after explicit approval of the model, data, budget and stop conditions | Planned |
| 06 - Scientific review | Assess reproducibility, limitations and measured results before any continuation | Planned |
| 07 - Ecosystem integration | Qualify telemetry, reports and interfaces with related KUZAI projects | Planned |

#### **`RELATION TO MINI-KUZAI`**

[Mini-Kuzai](https://github.com/Kusanagi8200/Mini-Kuzai) remains the independent experimental language-model research project developed from scratch.

KUZAI-TRAIN may reuse engineering lessons from Mini-Kuzai: controlled dataset preparation, reproducibility, isolated splits, bounded executions, checkpoint integrity and scientific reporting.

It does not replace Mini-Kuzai, inherit its training authorization or automatically access its frozen datasets or checkpoints. Mini-Kuzai's historical results are not KUZAI-TRAIN results. The existing Mini-Kuzai training freeze and BLIND restrictions remain unchanged.

#### **`GOGIT TECHNICAL REPORTING`**

[STEP 01A - GOGIT documentation](docs/GOGIT.md) defines the technical report format, immutable history, SHA-256 integrity and explicit publication gates. STEP 01E and the [STEP 01F final audit](reports/assistant-results/history/KUZAI-TRAIN-01F-FINAL-AUDIT-001.txt) are accepted: historical evidence, hosted CPU CI and the dedicated FHC2 environment were verified with 40 tests. STEP 01 is closed. STEP 02A uses the same GOGIT contract for the CPU-only feasibility study. No training has started.

#### **`EXECUTION AND SAFETY POLICY`**

- Separate planning, engineering qualification and scientific execution.
- Never start a training run without an explicitly approved protocol, dataset, configuration and compute budget.
- Maintain strict separation of TRAIN, VALIDATION and any held-out evaluation split.
- Preserve raw data, checkpoints and historical evidence according to their respective access controls.
- Verify backups and artifact integrity before modifying controlled assets.
- Stop on failed mandatory checks; disclose limitations and distinguish planned work from verified results.
- Keep secrets, private data and unapproved artifacts out of the public repository.

#### **`RELATED PROJECTS`**

- [Mini-Kuzai](https://github.com/Kusanagi8200/Mini-Kuzai) - experimental LLM research from scratch.
- [KUZAI-AGENTS](https://github.com/Kusanagi8200/KUZAI-AGENTS) - local agent orchestration and monitoring.
- [KUZAI-CHAT](https://github.com/Kusanagi8200/KUZAI-CHAT) - local AI conversation interface.
- [KUZAI.ORG](https://kuzai.org) - public project ecosystem.

---

#### **`NETWORK DOCUMENTATION`**

The [MAJ-THEKUZNETWORK procedure](MAJ-THEKUZNETWORK.md) coordinates the nine network repositories without modifying scientific histories or releasing a training authorization.

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**
