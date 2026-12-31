#### **`KUZAI-TRAIN`**

[![GITHUB](https://img.shields.io/badge/GITHUB-555555?style=flat-square&logo=github&logoColor=white)](https://github.com/Kusanagi8200/KUZAI-TRAIN)&#8202;![KUZAI-TRAIN](https://img.shields.io/badge/KUZAI--TRAIN-FFFFFF?style=flat-square)&#8202;![LOCAL AI](https://img.shields.io/badge/LOCAL%20AI-555555?style=flat-square)&#8202;![LLM TRAINING](https://img.shields.io/badge/LLM%20TRAINING-555555?style=flat-square)&#8202;![RESEARCH](https://img.shields.io/badge/RESEARCH-555555?style=flat-square)&#8202;![STATUS](https://img.shields.io/badge/STATUS-INTEGRATION%20QUALIFIED-555555?style=flat-square)



---

#### **`BUILD LOCAL. KEEP CONTROL. OWN THE STACK.`**


---

#### **`PROJECT OVERVIEW`**

KUZAI-TRAIN is the technical training support layer for [MINI-KUZAI](https://github.com/Kusanagi8200/Mini-Kuzai), the independent from-scratch LLM research project within THE KUZ NETWORK. Its purpose is to qualify the existing training environment, control future authorized run entry points, manage resource admission and observe the native trainer, without changing its scientific engine.

MINI-KUZAI retains exclusive ownership of the model architecture, tokenizer, datasets, scientific protocols, authorization, checkpoint semantics and results. KUZAI-TRAIN does not select or download third-party pretrained models or implement an alternative scientific training pipeline.


---

#### **`TABLE OF CONTENTS`**

Select a section to expand or collapse its contents. All sections are closed by default.

<details>
<summary><strong><code>CURRENT STATUS - 2026-12-23</code></strong></summary>

---

#### **`CURRENT STATUS - 2026-12-23`**

| Component | State |
| --- | --- |
| GitHub repository | Created |
| Project foundation | STEP 01 closed; historical STEP 02A PASS (45/45 hosted CPU tests) |
| Project scope | Corrected to MINI-KUZAI training support only; third-party baseline selection superseded |
| Native engine | V62 trainer / V60 model; V81 historical continuation, source audit in STEP 02B |
| Runtime and hardware qualification | STEP 03 operator-reported FHC2 Python/PyTorch/CUDA/BF16 synthetic qualification; no training |
| Adapter and execution control | STEP 02C-02 metadata-only adapter and STEP 04 synthetic resource/telemetry contracts; production adapter not implemented |
| Ecosystem integration | STEP 05J deployed and qualified; 104 CPU tests; historical consultation only |
| Live training supervision | STEP 05K installed; operational qualification with reservations |
| Training execution | No training authorized or launched by KUZAI-TRAIN |
| Scientific results | MINI-KUZAI remains authoritative; none claimed for KUZAI-TRAIN |


</details>

<details>
<summary><strong><code>PROJECT OBJECTIVES</code></strong></summary>

---

#### **`PROJECT OBJECTIVES`**

- Preserve and support the native MINI-KUZAI engine, without modifying frozen scientific inputs or code.
- Qualify local CPU/GPU, memory, storage and Python/CUDA/BF16 environment using read-only checks when separately authorized.
- Design an explicit, fail-closed execution adapter for approved source revisions and current scoped run authorizations.
- Verify artifact identity, backup/recovery boundaries, resource budgets and stop/review conditions.
- Provide bounded read-only progress, resource telemetry and GOGIT reports.
- Route technical fixture tests to GitHub-hosted CPU CI; never run scientific computations as an implicit local fallback.


</details>

<details>
<summary><strong><code>PROVISIONAL TECHNICAL ARCHITECTURE</code></strong></summary>

---

#### **`PROVISIONAL TECHNICAL ARCHITECTURE`**

| Layer | Owner / role |
| --- | --- |
| Model, tokenizer, data, loss and optimizer | MINI-KUZAI native engine and frozen protocols |
| Authorization and scientific results | MINI-KUZAI, explicit operator approval and START/FINAL contracts |
| Execution admission | KUZAI-TRAIN proposed metadata-only default and allowlisted adapter; no historical permit reuse |
| Local runtime | Existing MINI-KUZAI Python/PyTorch/CUDA environment; qualify read-only before any change |
| Resource control | FHC2 resource and concurrency checks, bounded execution, preservation of existing services |
| Artifact protection | Read-only checkpoint identity, capacity and backup verification; native format remains MINI-KUZAI |
| Technical CI and reports | GitHub-hosted CPU synthetic fixture tests and bounded GOGIT evidence |
| Telemetry | Historical consultation deployed and qualified; live training telemetry pending |

FHC2 remains the local target. No ML dependency installation, model change, runtime transition, service allocation or execution is approved by this document.


</details>

<details>
<summary><strong><code>FHC2 - VERIFIED TECHNICAL BASELINE</code></strong></summary>

---

#### **`FHC2 - VERIFIED TECHNICAL BASELINE`**

| Resource | Validated baseline |
| --- | --- |
| CPU | Intel Core i9-13900H, 14 physical cores / 20 logical threads |
| RAM | 31,776 MiB total |
| Storage | 936 GiB total; 830 GiB free at STEP 01C |
| GPU | NVIDIA GeForce RTX 5060 Laptop GPU (PCI 0x2D1910DE) |
| VRAM | 8,151 MiB total; 1,667 MiB free at STEP 01C (historical snapshot) |
| Python | Dedicated .venv, Python 3.12.3, pip 24.0 |
| PyTorch / CUDA runtime | Historical dedicated environment separate; STEP 03 existing MINI-KUZAI environment: PyTorch 2.13.0+cu130, native sm_120, synthetic CUDA/BF16 PASS (operator reports) |


</details>

<details>
<summary><strong><code>STEP 02A - HISTORICAL STUDY</code></strong></summary>

---

#### **`STEP 02A - HISTORICAL STUDY`**

The [generic feasibility study](docs/steps/STEP-02A-TRAINING-STRATEGY-FEASIBILITY.md) and [immutable STEP 02A GOGIT report](reports/assistant-results/history/KUZAI-TRAIN-02A-TRAINING-STRATEGY-STUDY-001.txt) remain preserved historical evidence (45/45 hosted CPU tests). Generic memory arithmetic is not runtime qualification. The previously proposed third-party model selection has been superseded by the corrected scope. The historical report's next-action field is preserved, not reinterpreted as current authorization.


</details>

<details>
<summary><strong><code>STEP 02B - MINI-KUZAI ENGINE AUDIT</code></strong></summary>

---

#### **`STEP 02B - MINI-KUZAI ENGINE AUDIT`**

[Source audit and revised integration boundary](docs/steps/STEP-02B-MINI-KUZAI-ENGINE-AUDIT.md) and [pinned metadata evidence](docs/steps/STEP-02B-MINI-KUZAI-SOURCE-EVIDENCE.json). The native V62 trainer operates the V60 model (1,184,512 parameters, vocabulary 1,024, context 2,048), and V81 historically resumed and closed its bounded training window. V86 verified controlled preparation parity on hosted CPU, not training. The audit reads source and public aggregates only, with no scientific execution or local runtime claim.


</details>

<details>
<summary><strong><code>STEP 02C-02 - ADAPTER CONTRACT</code></strong></summary>

---

#### **`STEP 02C-02 - ADAPTER CONTRACT`**

[Metadata-only interface and synthetic qualification](docs/steps/STEP-02C-02-MINI-KUZAI-ADAPTER-CONTRACT.md) define exact request, authorization-reference, receipt, resource and checkpoint identity boundaries. The reference validator never grants execution, even when synthetic fixtures pass. No production adapter, real permit, runtime modification or scientific execution is implemented.


</details>

<details>
<summary><strong><code>PROVISIONAL ROADMAP</code></strong></summary>

---

#### **`PROVISIONAL ROADMAP`**

| Milestone | Objective | Status |
| --- | --- | --- |
| 01 - Project foundation | Repository, GOGIT, FHC2 inventory and isolated Python environment | Closed - STEP 01F PASS |
| 02 - Native engine and adapter scope | Preserve historical STEP 02A; audit native MINI-KUZAI engine and define adapter contract | STEP 02B PASS; STEP 02C-02 contract and fixture qualification |
| 03 - Runtime qualification | Separately approved read-only check of existing MINI-KUZAI venv, CUDA/BF16, resources and storage | Qualified |
| 04 - Adapter qualification | Metadata-only resource and telemetry fixtures; authorization, artifact identity and entry-point interface remain synthetic | CPU CI qualification |
| 05 - Ecosystem integration | Historical consultation and live training supervision | STEP 05J PASS; STEP 05K installation closed with reservations |
| 06 - Authorized execution | Only under a new explicit MINI-KUZAI scientific protocol and authorization | Not authorized |


</details>

<details>
<summary><strong><code>RELATION TO MINI-KUZAI</code></strong></summary>

---

#### **`RELATION TO MINI-KUZAI`**

MINI-KUZAI remains the scientific project, and KUZAI-TRAIN its proposed technical support layer. The native trainer is not moved, copied, replaced or launched during the audit. KUZAI-TRAIN does not inherit or renew a historical training authorization, access frozen datasets or checkpoints, modify model parameters or trigger publication. No V87 start is authorized. All scientific decisions and results remain under MINI-KUZAI.


</details>

<details>
<summary><strong><code>GOGIT TECHNICAL REPORTING</code></strong></summary>

---

#### **`GOGIT TECHNICAL REPORTING`**

[STEP 01A - GOGIT documentation](docs/GOGIT.md) defines the technical report format, immutable history, SHA-256 integrity and explicit publication gates. STEP 01E and the [STEP 01F final audit](reports/assistant-results/history/KUZAI-TRAIN-01F-FINAL-AUDIT-001.txt) are accepted: historical evidence, hosted CPU CI and the dedicated FHC2 environment were verified with 40 tests. STEP 01 is closed. STEP 02A is immutable history; STEP 02B introduces a distinct metadata-only source review; STEP 02C-02 defines the synthetic adapter contract and guard fixtures. No training has started.


</details>

<details>
<summary><strong><code>EXECUTION AND SAFETY POLICY</code></strong></summary>

---

#### **`EXECUTION AND SAFETY POLICY`**

- Separate planning, engineering qualification and scientific execution.
- Never start a training run without an explicitly approved protocol, dataset, configuration and compute budget.
- Maintain strict separation of TRAIN, VALIDATION and any held-out evaluation split.
- Preserve raw data, checkpoints and historical evidence according to their respective access controls.
- Verify backups and artifact integrity before modifying controlled assets.
- Stop on failed mandatory checks; disclose limitations and distinguish planned work from verified results.
- Keep secrets, private data and unapproved artifacts out of the public repository.


</details>

<details>
<summary><strong><code>RELATED PROJECTS</code></strong></summary>

---

#### **`RELATED PROJECTS`**

- [Mini-Kuzai](https://github.com/Kusanagi8200/Mini-Kuzai) - experimental LLM research from scratch.
- [KUZAI-AGENTS](https://github.com/Kusanagi8200/KUZAI-AGENTS) - local agent orchestration and monitoring.
- [KUZAI-CHAT](https://github.com/Kusanagi8200/KUZAI-CHAT) - local AI conversation interface.
- [KUZAI.ORG](https://kuzai.org) - public project ecosystem.

</details>

<details>
<summary><strong><code>NETWORK DOCUMENTATION</code></strong></summary>

---

#### **`NETWORK DOCUMENTATION`**

The [MAJ-THEKUZNETWORK procedure](MAJ-THEKUZNETWORK.md) coordinates the nine network repositories without modifying scientific histories or releasing a training authorization.


</details>

<details>
<summary><strong><code>STEP 03 - FHC2 RUNTIME QUALIFICATION</code></strong></summary>

---

#### **`STEP 03 - FHC2 RUNTIME QUALIFICATION`**

[Runtime qualification and limits](docs/steps/STEP-03-FHC2-RUNTIME-QUALIFICATION.md). Operator-reported sync, inventory, native PyTorch and synthetic CUDA/BF16 checks passed. CI validates the evidence, not the live host. No model or checkpoint loaded; no training or V87 started. Next: review resource admission and telemetry design.


</details>

<details>
<summary><strong><code>STEP 04 - RESOURCE AND TELEMETRY CONTRACT</code></strong></summary>

---

#### **`STEP 04 - RESOURCE AND TELEMETRY CONTRACT`**

[Resource and telemetry design](docs/steps/STEP-04-RESOURCE-TELEMETRY-CONTRACT.md) adds fail-closed synthetic capacity, lock-state, contention and bounded progress review. The lock and GPU reservation are design only, no live telemetry or execution. Next: review the read-only ecosystem integration.


</details>

<details>
<summary><strong><code>STEP 04B - SYNCHRONIZATION RECEIPTS</code></strong></summary>

---

#### **`STEP 04B - SYNCHRONIZATION RECEIPTS`**

[Local sync receipt workflow](docs/steps/STEP-04B-SYNC-RECEIPTS.md) qualifies separate immutable receipts under `reports/sync/`. Hosted CPU tests use an isolated fixture remote. Actual receipt publication requires explicit operator action on FHC2; no model, training or service operation is involved.


</details>

<details>
<summary><strong><code>STEP 05A - READ-ONLY ECOSYSTEM PROJECTION</code></strong></summary>

---

#### **`STEP 05A - READ-ONLY ECOSYSTEM PROJECTION`**

[Source audit and historical projection](docs/steps/STEP-05A-ECOSYSTEM-PROJECTION.md) provides bounded public technical evidence with live training and resource states explicitly unknown. Producer-side qualification only; KUZAI-AGENTS and KUZAI-MONITOR consumer binding is not deployed.


</details>

<details>
<summary><strong><code>STEP 05B - READ-ONLY AGENTS BINDING</code></strong></summary>

---

#### **`STEP 05B - READ-ONLY AGENTS BINDING`**

[Qualified agent binding evidence](docs/steps/STEP-05B-AGENTS-BINDING.md) records KUZAI-AGENTS PR #82, 182/182 hosted CPU tests and the historical consultation monitor boundary. Runtime binding and deployment remain separate.


</details>

<details>
<summary><strong><code>STEP 05C-01 - GROUPED SYNCHRONIZATION</code></strong></summary>

---

#### **`STEP 05C-01 - GROUPED SYNCHRONIZATION`**

[Grouped synchronization receipts](docs/steps/STEP-05C-01-GROUP-SYNC-RECEIPT.md) bind both KUZAI-TRAIN and KUZAI-AGENTS clean synchronized source commits in a separate GOGIT receipt. CPU qualification only; live synchronization and controlled deployment are separate.


</details>

<details>
<summary><strong><code>STEP 05J - ECOSYSTEM INTEGRATION QUALIFICATION</code></strong></summary>

---

#### **`STEP 05J - ECOSYSTEM INTEGRATION QUALIFICATION`**

Historical KUZAI-TRAIN consultation is deployed on FHC2 through the
isolated KUZ-MINI profile and KUZAI-MONITOR.

- KUZAI-TRAIN: 104 CPU tests passed.
- KUZAI-AGENTS: 190 local CPU tests passed; remote CI passed.
- Controlled SSE and deployed agent qualification: 3/3 each.
- Monitor: three batches, six requests and three tool events verified.
- Database integrity, PHP and HTTP checks passed.
- Model server PID preserved during deployment.
- Initial automatic consultation failures remain documented.

[Final GOGIT qualification](reports/assistant-results/history/KUZAI-TRAIN-05J-INTEGRATION-QUALIFICATION-001.txt).


</details>

<details>
<summary><strong><code>STEP 05K - LIVE TRAINING SUPERVISION</code></strong></summary>

---

#### **`STEP 05K - LIVE TRAINING SUPERVISION`**

The STEP 05K technical installation is closed with documented
qualification reservations.

- Read-only training telemetry exporter deployed on FHC2.
- Protected snapshots and periodic refresh qualified.
- KUZ-MINI training telemetry tool successfully invoked through two LLM requests.
- KUZAI-MONITOR PHP integration and historical display qualified.
- Monitoring interface includes collapsible panels and permanent live generation.
- No training execution or scientific result is claimed.

Remaining qualification reservations:

- Exact LLM response conformity was not confirmed by the final runtime audit.
- Dynamic training graphs must be validated during the next authorized training.
- The exporter currently targets v62-margin-001; explicit binding to the next authorized run is required before execution.
- STEP 06 and production training execution remain unauthorized.

Qualification evidence:

- [Agent runtime audit](https://github.com/Kusanagi8200/KUZAI-TRAIN/blob/5f24eed53b5b5113dc6b1500f471968f7862d082/reports/terminal/latest.txt)
- [Agent deployment](https://github.com/Kusanagi8200/KUZAI-AGENTS/blob/839b76a70d7a92a4eb2368349e7c660bff8426b9/reports/terminal/latest.txt)
- [Monitor preflight](https://github.com/Kusanagi8200/KUZAI-MONITOR/blob/48b5c0587eac3e1d21a8510014224d818a8674d8/reports/terminal/latest.txt)

Historical qualification data must not be presented as live training
state. STEP 06 remains gated. No training, BLIND access or V87 start
is authorized.


</details>

<details>
<summary><strong><code>LOCAL REPOSITORY SYNCHRONIZATION - FHC2</code></strong></summary>

---

#### **`LOCAL REPOSITORY SYNCHRONIZATION - FHC2`**

The operator command `majkuznetwork` (`/usr/local/bin/majkuznetwork`) synchronizes ten configured local Git checkouts using fast-forward-only pulls, skipping dirty worktrees and verifying remote heads. Timestamped private backups are checked with SHA-256 before updates. It does not push, deploy to the VPS, restart services or authorize training. On 2026-12-23 its process umask was corrected to `022` to preserve web-file readability; backup directories remain private (0700). Syntax and backup integrity passed; web-file permissions during a subsequent changed-file pull remain to be verified. This Bash command is distinct from the documentary [MAJ-THEKUZNETWORK](MAJ-THEKUZNETWORK.md) procedure and from GOGIT-LITE report publication.


</details>

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2027`**
