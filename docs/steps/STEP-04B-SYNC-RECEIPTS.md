#### **`KUZAI-TRAIN - STEP 04B / SYNCHRONIZATION RECEIPTS`**

Local sync commands previously printed status only. The operator supplied STEP 04 sync PASS with a verified backup and no training or V87 start. That result is operator-reported, not an independently published receipt. This step qualifies a reusable local publisher on hosted CPU fixtures.

##### **`PUBLICATION CONTRACT`**

After a separately authorized backup and fast-forward synchronization to an exact main commit on FHC2 as root, run:

```bash
python3 -B tools/gogit_sync.py --expected "$EXPECTED" --publish
```

The expected SHA names the synchronized technical repository before the receipt commit. The publisher checks the exact clean main checkout, approved origin, local/remote SHA equality, current immutable technical report and its original input hashes. It takes the existing Git-local GOGIT lock, creates and verifies a timestamped full Git bundle and SHA-256 manifest, then publishes exactly four receipt files under `reports/sync/`, including immutable history. Previous latest receipt files are backed up and verified by the existing GOGIT helper. It never writes `reports/assistant-results/`.

No raw logs, host paths, credentials, data or service state are published. The report's `REMOTE_SYNC_PREPUBLICATION=PASS` describes the pre-receipt source, not a future remote observation. The successful push adds a single report-only commit; the publisher verifies exact local/remote equality afterward. A reader can verify receipt/history bytes, source commit, report digest, and the publication commit's parent. A newer technical update may require a new sync.

On any failure stop, preserve the local state and inspect the error; never retry an incomplete commit/push blindly. No force push, training, GPU test, service restart or V87 start. CI exercises only isolated temporary bare Git remotes and never contacts FHC2. A live receipt is generated exclusively by explicitly authorized execution on FHC2.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**
