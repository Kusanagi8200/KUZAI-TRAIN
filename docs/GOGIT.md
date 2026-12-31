#### **`KUZAI-TRAIN - GOGIT`**

##### **`STEP 01A / TECHNICAL BOOTSTRAP`**

Independent, standard-library-only technical reporting. No model, dataset, checkpoint, CUDA or inference dependency is installed or accessed by this step.

#### **`LOCAL SELF-TEST`**

From a clean `main` checkout of KUZAI-TRAIN:

```bash
python3 -B tools/gogit.py --step KUZAI-TRAIN-01A-GOGIT-BOOTSTRAP-001 --check
```

This verifies the committed audit/test inputs and runs only the fixed GOGIT fixture tests. It outputs the marker, step, status, source commit, bounded metrics and next action. It neither commits nor pushes, and does not launch training. Failed checks return a nonzero exit code without exposing raw output.

#### **`PUBLIC REPORT CONTRACT`**

- Schema version 1; fixed step identifier and enumerated status/next action.
- Source commit and SHA-256 of both committed producer and test source.
- Numeric, allowlisted metrics only; no hostnames, raw logs, datasets, paths to private data or credentials.
- Immutable `reports/assistant-results/history/<STEP_ID>.json` and matching `.txt`, with corresponding `latest.json` and `latest.txt`.
- First report may be created in an isolated development environment; its execution scope must not be presented as FHC2 validation.
- No report can grant training or scientific execution authority.

#### **`PUBLICATION GUARDS`**

The explicit `--publish` mode is reserved for an authorized first publication from a synchronized clean `main` checkout on FHC2 (root). It refuses another remote, historical duplicates, unsafe symlinks, invalid reports, failed tests and divergence. It uses a Git-local publication lock and SHA-256-verified timestamped backups of any previous latest pair under `/root/KUZAI-TRAIN-backups/gogit`. It stages precisely the four report files, checks the staged diff, commits, pushes without force, and verifies the remote head. No automatic retry or rollback is attempted after a failure; inspect the exact local state before resuming. An existing immutable 01A report is never overwritten; subsequent steps require their own separately reviewed audit and identifier.

#### **`LIMITS`**

STEP 01A qualifies the report schema and fixture-tested controls in an isolated development environment. STEP 01B adds a bounded FHC2 initialization audit. Hardware, runtime and GitHub Actions qualification are distinct later steps. No training has been authorized by this bootstrap.

#### **`STEP 01B / FHC2 INITIALIZATION`**

From a clean, synchronized `main` checkout at `/root/GitHub-KUZAI-TRAIN/KUZAI-TRAIN`, on FHC2 as root, after explicit STEP 01B authorization:

```bash
python3 -B tools/gogit.py --step KUZAI-TRAIN-01B-LOCAL-INITIALIZATION-001 --publish
```

The audit verifies the host, root user, exact checkout path, repository identity and synchronization, accepted STEP 01A report and committed test source. It runs only the bounded fixture tests (including a temporary local bare-Git publication simulation), backs up the previous latest pair and publishes the immutable STEP 01B report. Failure stops the transaction; do not overwrite or retry blindly. No training, GPU workload, model download, service restart or BLIND access is part of this step. The successful report authorizes no further execution.

#### **`STEP 01C / READ-ONLY FHC2 INVENTORY`**

After acceptance of the immutable STEP 01B GOGIT report, from the synchronized FHC2 checkout:

```bash
python3 -B tools/gogit.py --step KUZAI-TRAIN-01C-READONLY-INVENTORY-001 --publish
```

The audit verifies the preceding report and fixed committed inputs, then reads bounded CPU topology, RAM, filesystem capacity, Ubuntu/kernel versions, Python/Git versions and NVIDIA GPU/driver memory information. `nvcc` is checked only when on PATH; PyTorch distribution metadata is read without importing PyTorch. The GPU query reports a telemetry snapshot, not an allocation or workload. All public fields are allowlisted integers; raw command output, hostnames, identifiers, private paths and credentials are excluded. Capacity and availability are distinct. Missing mandatory data or failed tests stop publication. The report transaction itself writes only the GOGIT report files and the verified backup of the preceding latest pair. No model, dataset, service, package or checkpoint is modified; no training or inference is executed.

#### **`STEP 01D / PYTHON ENVIRONMENT AND GPU IDENTITY`**

After acceptance of STEP 01C, create a new dedicated `.venv` inside the synchronized FHC2 checkout using the standard-library `venv` module with `--copies`. The directory is ignored by Git. Bundled `ensurepip` initializes pip; no remote package source, model or dataset is needed. Stop if the directory already exists or creation fails. Do not edit the existing Mini-Kuzai environment or install into system Python.

```bash
python3 -I -m venv --copies .venv
python3 -B tools/gogit.py --step KUZAI-TRAIN-01D-PYTHON-QUALIFICATION-001 --publish
```

The audit checks the exact venv prefix, distinct base prefix, interpreter, disabled system/user site-packages, isolated pip metadata and CLI, matching Python version and absence of PyTorch. The GPU identity is read via `nvidia-smi`: exact allowlisted NVIDIA product name and hexadecimal PCI product/vendor identifier (not a serial number or bus address); total VRAM and GPU count must match the preceding inventory. These two bounded identity strings are explicitly permitted for STEP 01D; no raw output is published. Historical reports remain unchanged. No model or ML dependency is installed, no CUDA computation or training is started, and no existing service is restarted. PyTorch/CUDA runtime qualification requires a separate authorized step.

#### **`STEP 01E / GITHUB ACTIONS CPU CI`**

The [CPU CI workflow](../.github/workflows/cpu-ci.yml) runs only bounded technical fixture tests on a GitHub-hosted Ubuntu 24.04 CPU runner with system Python 3.12, read-only repository permissions and credentials excluded from the checkout. The checkout action is pinned to a verified commit; no dependency installation, model loading, training, inference, BLIND access or GPU allocation is performed. The job checks the runner, repository, exact commit, disabled GPU visibility, accepted historical STEP 01D evidence and committed audit-source hashes before testing.

The hosted job emits a bounded `GOGIT_JSON` report and the SHA-256 of its canonical JSON into the job log. A separately verified successful run, job and source commit are required before the report is published to `latest` and immutable history. The workflow never pushes or modifies the repository. Report-only commits do not trigger this workflow; later technical changes can run CI without overwriting the initial STEP 01E evidence.

#### **`STEP 01F / FOUNDATION FINAL AUDIT`**

The final CPU workflow emits a distinct `KUZAI-TRAIN-01F-CPU-CI-PROOF-001` report. The initial STEP 01E report is immutable. A successful hosted proof and externally verified run/job receipt are stored in `reports/ci/`; the receipt binds the canonical report SHA-256, source commit, run, attempt and job. The later FHC2 audit verifies those committed proof inputs and their source ancestry, rather than claiming a new GitHub API observation from FHC2.

```bash
python3 -B tools/gogit.py --step KUZAI-TRAIN-01F-FINAL-AUDIT-001 --publish
```

The final audit checks the five historical reports (01A-01E), exact source-commit bytes and SHA-256 sums of their audit inputs, final hosted CI proof, documentation identity, independently qualified venv, and unchanged GPU identity and VRAM. It runs only the fixed technical fixtures and read-only identity queries on FHC2. A successful report closes the technical foundation, not a training protocol or scientific result. Any future model, data, training strategy, budget or execution needs a separate approved scope.

#### **`STEP 02A / TRAINING STRATEGY STUDY`**

The current CPU workflow runs `python3.12 -B tools/gogit_ci.py --training-study` on a GitHub-hosted CPU runner. It verifies accepted STEP 01C and 01F evidence, including historical source hashes, and calculates deterministic memory estimates using the Python standard library. The fixed report includes estimated tensor memory, historical FHC2 capacity and availability, a proposed reserve, and explicit no-training guards. The study does not qualify CUDA or measure GPU memory usage. A successful CI log, source commit, job and canonical SHA-256 must be verified before publishing the immutable study report; no previous report is overwritten. Selection of a baseline is a separate decision.

#### **`STEP 02B / MINI-KUZAI ENGINE AUDIT - CORRECTED SCOPE`**

KUZAI-TRAIN supports the native MINI-KUZAI trainer only. The STEP 02A generic-study reports, source hashes and historical next action are immutable; the third-party model selection proposal is superseded. No historical training authorization can be reused.

The current CPU workflow runs `python3.12 -B tools/gogit_ci.py --mini-kuzai-audit` on GitHub-hosted CPU. It verifies the accepted STEP 02A historical report and original source hashes, the pinned reviewed-source metadata manifest and the complete fixed regression and guard fixture suite. The 20 upstream file SHA-256 and Git blob identities were checked during source review; CI verifies the committed evidence digest and does not fetch/import or rerun MINI-KUZAI. Report metrics explicitly distinguish historical observations from current execution. No corpus, tokenizer data, checkpoint, BLIND, GPU, ML dependencies, model download, service restart, training or V87 start.

The distinct `KUZAI-TRAIN-02B-MINI-KUZAI-ENGINE-AUDIT-001` report must be accepted only after successful hosted run, job, exact source and canonical GOGIT SHA-256 verification. Report-only publication preserves prior immutable history and uses a verified backup of latest. The next action is `REVIEW_MINI_KUZAI_ADAPTER_CONTRACT`; it does not authorize implementation, local runtime changes or a scientific run.

#### **`STEP 02C-02 / MINI-KUZAI ADAPTER CONTRACT`**

The current CPU workflow runs `python3.12 -B tools/gogit_ci.py --adapter-contract` on GitHub-hosted CPU. It verifies STEP 02B immutable evidence and original source hashes, then runs the full regression and synthetic contract fixture suite. The [contract](steps/STEP-02C-02-MINI-KUZAI-ADAPTER-CONTRACT.md) defines a metadata-only reference validator, not a production launcher. The fixture scopes, permit, receipt, budget, resource evidence and checkpoint digest are invented and cannot authorize execution. Every review response denies execution authority.

Publish distinct `KUZAI-TRAIN-02C-02-ADAPTER-CONTRACT-001` only after successful hosted run, job, exact source and canonical GOGIT SHA-256 verification. Report-only publication preserves prior immutable history and uses a verified latest backup. `REVIEW_READONLY_FHC2_RUNTIME_INVENTORY` requires separate approval before local probes; no Mini-Kuzai writes, trainer invocation, real permit, data/checkpoint/BLIND access, package installation, training, service restart or V87 start.

#### **`STEP 03 / FHC2 RUNTIME QUALIFICATION`**

GitHub-hosted CPU CI validates the bounded operator-reported STEP 03A-03D observations, the STEP 02C immutable history and source hashes, and the full regression suite. It does not connect to FHC2, rerun CUDA, or independently measure live resources. The distinct STEP 03 report describes only a small synthetic GPU probe reported by the operator. Publish after successful hosted run, exact source and canonical GOGIT digest verification, preserving immutable history and the previous latest pair. No scientific execution or V87 authorization is granted.

#### **`STEP 04 / RESOURCE AND TELEMETRY CONTRACT`**

GitHub-hosted CPU CI verifies the historical STEP 03 report and its original inputs, and runs all technical regression fixtures plus strict synthetic resource and telemetry reviews. The reference contract does not acquire a lock, allocate a GPU, collect live telemetry, dispatch a stop, load a model, authorize training or change a service. Publish after successful hosted run and canonical report digest verification. Next review the read-only ecosystem integration; live execution remains prohibited.

#### **`STEP 04B / LOCAL SYNC RECEIPT PUBLICATION`**

The [sync receipt contract](steps/STEP-04B-SYNC-RECEIPTS.md) adds an explicitly authorized FHC2 publisher under `reports/sync/`, separate from immutable technical reports. GitHub Actions CPU qualifies it on a temporary bare Git remote, verifies accepted STEP 04 source hashes and regression fixtures; it performs no real FHC2 synchronization or publication. Both latest pairs remain separate. The reader must distinguish prepublication synchronization from the new receipt commit. No training or V87 authorized.

#### **`STEP 05A / READ-ONLY ECOSYSTEM PROJECTION`**

Hosted CPU CI verifies the pinned KUZAI-AGENTS source review manifest, STEP 03-04B historical reports and the actual immutable FHC2 sync receipt publication evidence, then qualifies the bounded historical JSON projection and regression fixtures. It does not run KUZAI-AGENTS, contact FHC2, measure live resources, authorize training or modify monitor/services. Next review the separate read-only consumer binding. V87 remains prohibited.

#### **`STEP 05B / READ-ONLY AGENTS BINDING`**

Hosted CPU CI validates the externally reviewed KUZAI-AGENTS PR #82 successful CPU/source evidence, immutable STEP 05A source hashes and regression fixtures. The isolated KUZ-MINI tool and Monitor consultation metadata are qualified in the upstream repository only, not deployed. The report grants no runtime, service, training or V87 authority.

#### **`STEP 05C-01 / GROUPED SYNC RECEIPT`**

[Grouped receipt qualification](steps/STEP-05C-01-GROUP-SYNC-RECEIPT.md) preserves version 1 history and adds optional version 2 KUZAI-AGENTS source and verified backup metadata. Hosted CPU tests use two isolated bare remotes, never FHC2. A real grouped receipt requires explicit host-side sync and publication. Deployment remains separately reviewed.

#### **`STEP 05J / INTEGRATION QUALIFICATION`**

Hosted CPU CI validates bounded operator-reported FHC2 integration evidence.
The automatic factual consultation failed three times. Explicit named tool
selection followed by a tool-disabled second turn passed three SSE trials
and three deployed AgentEngine trials. Monitor matched three batches,
six requests and three accepted tool events.

Upstream KUZAI-AGENTS commit:
`619aeb149f08d7fa1f05d6a2b120d981909d9f6c`.

Upstream CPU CI run: 51368538002 (success, 190 local CPU tests reported).

The consulted GPU capacity is historical, not live telemetry.
CI does not contact FHC2 or repeat inference. Historical service restart
is distinct from CI execution. No training or V87 authority is granted.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2027`**
