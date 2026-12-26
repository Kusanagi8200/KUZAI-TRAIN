#### **`KUZAI-TRAIN - STEP 02C-02 / MINI-KUZAI ADAPTER CONTRACT`**

##### **`SCOPE AND AUTHORITY`**

STEP 02B identified the native MINI-KUZAI V62 trainer and V60 architecture. Source review is pinned in the [engine audit](STEP-02B-MINI-KUZAI-ENGINE-AUDIT.md). This step defines a versioned metadata interface to support that engine. It does not import, copy, replace or invoke it. There is no production adapter, authorization generator, GPU reservation, subprocess launcher, checkpoint loader, network client or service integration in this step.

MINI-KUZAI remains the exclusive scientific authority for model, tokenizer, data, objective, optimizer, budgets, authorization, checkpoint semantics, START/FINAL and scientific interpretation. KUZAI-TRAIN will be a technical admission, observability and artifact-protection layer, never an alternative scientific engine.

The operator reported `SYNC_STATUS=PASS` for the preceding FHC2 synchronization. No independent live host connection or runtime probe is part of this CI step.

##### **`TARGET CONTROL FLOW - DESIGN ONLY`**

1. MINI-KUZAI supplies a versioned, explicitly scoped request and independently verified scientific authorization reference.
2. KUZAI-TRAIN checks request identity, exact pinned source revision, allowlisted symbolic entry point, protocol/data-manifest identities, approved budget, receipt, current authorization, and replay state.
3. Separately authorized local read-only probes provide fresh resource and trusted artifact metadata; an unknown observation blocks admission. Resource reservation and run locking must be atomic in a future implementation.
4. Only a later separately approved execution adapter may resolve a symbolic entry point to an exact argument vector. It must not accept arbitrary commands, paths or environment overrides from requests, reuse V62/V81 permits, interpret historical reports as permits or automatically resume/retry.
5. The native engine remains responsible for model execution and scientific stop semantics; technical progress and health are projected read-only to bounded GOGIT metrics.
6. Scientific FINAL, publication and any additional development boundary remain separate MINI-KUZAI decisions.

The reference validator delivered here implements only steps 1-3 as invented in-memory examples, and returns a metadata review result, never an admission or execution token. It has no call path to step 4.

##### **`REQUEST / EVIDENCE / RESPONSE INTERFACE`**

The [reference validator](../../tools/adapter_contract.py) defines strict exact-key contracts. Unknown keys fail closed. No payload contains raw data, an executable command or a real checkpoint path.

| Envelope | Fields / intent |
| --- | --- |
| Request identity | Schema version, fixture scope, project, scientific step, request ID, operation |
| Scientific identity | Source commit, protocol SHA-256, data-manifest SHA-256, allowlisted symbolic entry point |
| Scope | Review-start or review-resume only; execution requested must be false |
| Budget | Bounded optimizer steps, exposure tokens and wall seconds; fixture limits are not scientific budgets |
| Checkpoint | Absent for start, bound digest for resume; no bytes read or deserialized |
| Evidence identity | Fixture scope and project; synthetic reviewed source metadata must match request |
| Permit | Fixture-only issuer, status, exact request digest, issued/expiry interval, training authorization false; digest bound to payload and replay flag false |
| Receipt | Fixture-only not-published START reference, exact request binding and digest; never a real START receipt |
| Resource metadata | Fresh observation time, capacity/free/estimated-required memory, reserve, synthetic exclusivity, inactive lock |
| Response | METADATA_REVIEW_PASS or DENIED, bounded reason code and all execution/training/V87/BLIND/checkpoint-access flags false |

Canonical digests are computed with sorted compact ASCII JSON and SHA-256. The fixture identity, revision and symbolic entry point are intentionally artificial. Matching digests prove internal fixture consistency only, not real operator identity, provenance, authentication or authorization. Real permit verification, trusted clock, replay ledger, device admission, checkpoint pre-deserialization integrity and TOCTOU/race controls must be designed and qualified before any future adapter implementation can be eligible for use.

A future live contract must use data obtained from independently authenticated MINI-KUZAI records, not self-asserted permission or resource flags supplied by an untrusted request. Scope and provenance must be verified before reading any scientific artifact. Missing/mismatched identity, expiry, replay, untrusted or stale resource evidence, concurrent runs and unexpected commands must block. Actual permit creation, execution or restart is not part of this design.

##### **`NATIVE ENGINE INTEGRATION BOUNDARY`**

- Keep V62 trainer, V60 model, tokenizer, loss, source, data and run artifacts in MINI-KUZAI. No inherited authorization from historical V62/V81 execution.
- The V62 CLI's verify-only mode is not safe for metadata-only review: its runtime verification checks CUDA/BF16 and reads frozen training streams and validation. Do not invoke it in STEP 02C or the read-only runtime inventory.
- V86 historical CPU preparation parity is not training and must not be rerun. Technical CPU fixture execution remains GitHub Actions only.
- Future runtime qualification must inspect existing FHC2 Python/CUDA/BF16 stack and live memory, preserve inference services and verify storage headroom. It must not install dependencies or load a real model or checkpoint.
- Future observability must consume bounded allowlisted progress metadata only: lifecycle state, step/exposure counters, resource usage and stop category; no raw data, private logs, checkpoints or automatic publication. KUZAI-AGENTS / KUZAI-MONITOR integration is a later separately reviewed step.

##### **`SYNTHETIC QUALIFICATION`**

[Fixture tests](../../tests/test_adapter_contract.py) cover successful metadata-only start/resume review, foreign/real scopes, historical versions and V87, execution flags and live operations, unknown fields/commands, missing metadata, source/entrypoint mismatch, strict numeric budget types and ceilings, non-review permits, digest tampering, expiry and future permits, replay, receipt mismatch, active lock, stale resource snapshot, reserve/availability failure, resource exclusivity, checkpoint identity, purity of the reference validator and GOGIT no-execution guards.

All examples are synthetic. Even a passing fixture returns execution_authorized=false, training_authorized=false, training_started=false, v87_started=false, blind_access=false and checkpoint_access=false. No deployment, network access, package installation, model loading, trainer invocation, GPU allocation, real permit creation or scientific execution.

##### **`NEXT ACTION - REVIEW READ-ONLY FHC2 RUNTIME INVENTORY`**

Before STEP 03, review the exact read-only inventory and resource/compatibility probes on FHC2. Maintain the existing MINI-KUZAI venv and service state. No model or dataset opening, trainer import, checkpoint access or training. Any subsequent implementation or live run requires its own separate operator approval. V87 remains prohibited.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2026`**
