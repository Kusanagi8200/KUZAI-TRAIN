#### **`KUZAI-TRAIN - STEP 05C-01 / GROUPED SYNC RECEIPT`**

The STEP 04B sync publisher now supports a distinct schema version 2 receipt. Version 1 receipts remain unchanged and verifiable. After explicitly authorized, backed-up fast-forward synchronization of both clean main checkouts, run:

```bash
python3 -B tools/gogit_sync.py --expected "$TRAIN_EXPECTED" --agents-expected "$AGENTS_EXPECTED" --publish
```

The publisher verifies the fixed FHC2 root paths, allowed remotes, exact local and remote main commit of each repository, and the accepted KUZAI-TRAIN technical report. It creates and verifies separate Git bundles and SHA-256 manifests, then publishes only the four sync receipt files in KUZAI-TRAIN. KUZAI-AGENTS receives no commit or push from this publisher. The receipt includes both source commit identities and prepublication synchronization and backup checks. It rechecks both repositories before and after the non-force receipt push. These checks are point-in-time observations, not an atomic distributed repository lock. If either check fails, stop and inspect; no blind retry or force push.

Hosted CPU CI validates the existing STEP 05B history and isolated two-remote fixture; no actual FHC2 access, runtime export, deployment, service restart, training or V87 start. Next synchronize the two checkouts and review controlled deployment separately.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2027`**
