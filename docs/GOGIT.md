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

STEP 01A qualifies the report schema and fixture-tested controls in an isolated development environment. The FHC2 checkout, live Git publication path, hardware, Python runtime qualification and GitHub Actions workflow are distinct later steps. No training has been authorized by this bootstrap.

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**
