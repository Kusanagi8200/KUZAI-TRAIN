#### **`KUZAI-TRAIN - STEP 04 / RESOURCE ADMISSION AND TELEMETRY CONTRACT`**

##### **`BOUNDARY`**

The existing MINI-KUZAI engine remains the sole scientific and execution authority. The STEP 02C metadata-only request/permit/entrypoint/checkpoint review is unchanged. This step adds resource and progress-review fixtures. It does not implement a launcher, live resource reservation or stop mechanism, write a permit, modify services, read datasets, load models or access checkpoints.

##### **`RESOURCE REVIEW`**

A future technical gate must independently collect a fresh, trusted GPU, RAM and writable-target storage snapshot; validate a reviewed worst-case resource estimate and reserve; check instance identity, other workloads, and inference health. Missing, stale, future, mismatched or unknown evidence denies admission. Required resources plus reserves must fit the measured available capacity. Fixture-only GPU reserve floor 1,024 MiB is not a production budget. GPU sharing is denied by default when target-device occupancy is known or unknown, even when nominal capacity appears sufficient. Existing services must never be stopped automatically.

The STEP 03 operator snapshot showed 1,667 MiB free with the inference service active. It is not a current measurement or evidence of exclusive GPU use. No real training memory estimate exists; the design therefore cannot authorize a run today.

##### **`ATOMIC ADMISSION - FUTURE IMPLEMENTATION`**

1. Authenticate a fresh MINI-KUZAI scientific authorization bound to exact source, protocol and budget. Verify the authorization and artifact digest before reading any scientific artifact.
2. Acquire an OS-held exclusive, per-device lock maintained for the entire execution lifetime. Lock creation and acquisition must be atomic, protected against symlinks, and never rely on a PID or user-supplied boolean alone. Do not remove stale files blindly; kernel lock ownership, run identity and recovery ledger must be checked.
3. While holding the lock, recheck current resource capacity, contention and inference health, verify replay ledger and exact allowlisted invocation. If any check fails, release the lock without launching.
4. Cooperating processes must honor the same reservation gate; an OS file lock alone does not reserve GPU memory against unrelated software. A live adapter needs a separately qualified contention policy and explicit permission, not a bypass of existing inference.
5. Ownership, failure cleanup and release require a crash/recovery qualification. No automatic retry, resume, service restart or forceful stop is authorized.

The reference review in this step acquires no lock and returns no admission token. Fixture input flags are not independently authenticated live evidence.

##### **`READ-ONLY TELEMETRY`**

The synthetic projection validates exact schemas, ordered sequence, monotonic counters, resource bounds, valid lifecycle transitions and freshness. It exposes allowlisted step/exposure counters, elapsed time, memory usage and stop category only. A reached approved budget or stop/failure observation requests review, never sends a signal. A terminal state cannot transition back to running. A future exporter must authenticate the native run identity and evidence, handle gaps/stale samples without guessing, report unobservable fields as unknown, and keep private raw logs and artifacts off the dashboard and public GOGIT reports.

##### **`CI AND NEXT ACTION`**

Technical fixtures run on GitHub Actions CPU. No live telemetry, trainer invocation, GPU workload or production deployment. Review an isolated read-only integration with KUZAI-AGENTS and KUZAI-MONITOR next; inspect their existing schemas before proposing changes. Any live collector, service configuration, lock implementation, scientific authorization or execution requires separate approval. V87 remains prohibited.

---

##### **`THE KUZ NETWORK - KUSANAGI8200 - @2027`**
