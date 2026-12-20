# Testing and Caching

Rules for the test runner, the suite and the caches that keep both the edit
loop and repeated gates fast. These apply in full whether or not the project
is production-sensitive. Mechanisms are examples; the invariants are binding.

## 1. Suite integrity

### Zero hidden failures, enforced mechanically

- No skip, ignore, expected-failure, quarantine or retry-until-green
  mechanism.
- Fail when the test directory holds any unrecognized, disabled, renamed or
  link-type file the runner would not execute.
- Fail when a filter matches zero files; a file runs zero cases; a file exits
  zero without printing its completion line; a test function is defined but
  never called, or duplicated; or a full run leaves any compiled or source
  test unexecuted. Reconcile the build system's authoritative test discovery
  against per-test pass/fail/ignore evidence, and detect tests hidden in
  non-member packages or uncompiled files.
- Keep unit, component and integration tiers distinct. Prefer the highest
  tier that fits the budget. Do not mock your own modules: test through real
  boundaries with real dependencies or declared deterministic or
  fault-injecting implementations of an interface.

### Safe for hundreds of concurrent runs on one host

- No fixed ports, global paths, shared queue names, or writes outside the
  test's own temporary directory.
- No sleeps or wall-clock polling. Control clocks, randomness, scheduling,
  retries and I/O or crash faults through explicit deterministic interfaces.
- Order-independent: a filtered run means the same as a full run.
- Share expensive running resources; isolate state by unique names,
  namespaces or directories. Never share broad input fixtures: one shared
  fixture invalidates every test's cache key on any edit.

### Traceability and structural guards

- Pin mandatory requirements with explicit test citations (for example
  `# Spec: REQ-...`). A guard fails on uncited mandatory requirements, stale
  citations or malformed blocks, with explicit, audited marking for
  not-yet-built specs or deferred scenarios. In th-projects repositories the
  [spec format](../../../references/spec-format.md) and its trace check are
  this guard.
- Enforce module dependency direction offline from build metadata.
- Enforce documentation integrity: relative links, heading anchors, closed
  fences, opening titles.

### Anti-over-testing and scheduled curation

- Each new test catches a plausible bug no existing test catches, and is
  shown to fail when the behavior it pins is removed or mutated. A redundant
  test is a review defect.
- Run a **curation round** when the 80% budget warning fires, the test count
  doubles, or a fixed cadence (for example two weeks) passes: measure cost,
  merge or rewrite implementation-welded tests, delete redundancies while
  holding requirement coverage. [compact](../../compact/SKILL.md) and
  `/th-engineering` test-rigor own the method.
- Run periodic fresh-context **pursuit rounds** that judge surfaces against
  the ideal, rank the top moves and execute small reversible ones at once
  ([relentless-vision-pursuit](../../relentless-vision-pursuit/SKILL.md)).

## 2. Fast targeted iteration

- `test <filter>` runs targeted files in seconds.
- `test-affected [BASE]` selects impacted packages or targets from the build
  or dependency graph since `BASE` (default: merge-base with the landing
  branch). Fall back to the whole workspace on root config, lockfile or
  shared-fixture changes. Never use unchecked hand-written file-to-test maps.
  Selection is edit-loop feedback only; the gate still proves full coverage.

## 3. Three layers of clone-local reuse

Store all three under the git common directory so every worktree shares
them. Caller environment variables can never select or override the store.

### Layer 1: tree-level gate pass (`gate-pass/<tree-hash>`)

Instant reuse across worktrees for an identical committed tree. Written only
on success, never on failure.

### Layer 2: third-party dependency cache (`dep-cache/<key>`)

- Caches locked external dependencies only, filtered by an allowlist built
  from offline dependency metadata, so no workspace package, artifact or test
  verdict survives. Workspace code always builds fresh.
- Key on lockfiles, manifests, local registry, toolchain, OS and CPU
  architecture, and digests of host native build tools.
- Use non-blocking locks: shared for a hit, exclusive for publish, and an
  immediate fallback to an ephemeral cold build when busy. Never delete lock
  files. Evict by bounded LRU; self-heal on corruption.
- Bypass with `--no-dep-cache`.

### Layer 3: per-check and per-test pass reuse (`test-reuse/<key>`)

Six soundness rules, all mandatory:

1. **Complete key and curated tool path.** Declare every permitted host binary
   (required and optional) in a committed manifest (for example
   `tools/host-tools.json`). Hash each resolved binary's content plus version
   probes, including wrapper scripts and pinned toolchains directly, never
   shims. Run checks and tests with an ephemeral tool path exposing only the
   declared tools (symlinks, hard links, copies or shims-to-absolute-paths,
   whichever the OS supports). Keys hash committed `(path, mode, content)`,
   the gate, runner, harness and manifest bytes, time limits, fixed
   environment and host-tool digest; never non-deterministic compiled binary
   hashes. Refuse standalone reuse on dirty worktrees.
2. **Narrowing by graph or physically isolated declaration.** Every check and
   test defaults to whole-tree keying unless narrowed mechanically from the
   build graph or by validated declarations (for example
   `# test-reuse: inputs ...`). High-risk tests may declare
   `# test-reuse: whole-tree`. On a miss, build and run each narrowed unit in
   an isolated view containing only its keyed inputs, so any undeclared read
   fails immediately (file-not-found). Use whatever isolation the platform
   provides: a materialized copy, sandbox, container or mount namespace.
3. **Staged subset builds without artifact leakage.** Share build outputs
   across missed subsets only along monotone inclusion chains; copy-on-write
   clone or purge artifacts before moving to an incomparable closure.
   Validate the unmodified full lockfile offline first.
4. **Sticky failures and `FLAKY` detection.** Coordinate per key with a lock.
   A `.fail` marker is never reused as a pass and never silently overwritten.
   Before writing `.pass`, re-check `.fail` under the exclusive lock: if a key
   that failed now passes, report `FLAKY`, exit non-zero and invalidate any
   tree-level pass. Classify host-prerequisite failures (for example a
   missing local package cache) before sticky recording so a host repair does
   not mark keys flaky.
5. **Complete coverage reconciliation.** A reused pass carries its verified
   execution evidence so full-suite completeness still catches newly added
   unrun tests or removed invocations.
6. **Reuse-nothing audit mode (`--no-reuse`).** Skip tree-pass, dep-cache and
   test-reuse reads, build cold and run everything fresh, while still
   recording sticky failures, removing stale passes on failure and catching
   `FLAKY`. Test processes never see the store path or hold a writable handle
   to it.
