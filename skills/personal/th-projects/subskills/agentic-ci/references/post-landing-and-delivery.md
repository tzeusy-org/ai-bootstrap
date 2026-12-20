# Post-Landing Verification and Delivery

What runs after a landing, and how the same determinism carries into staging,
compatibility and release. `LANDING` is `main` for a project that is not
production-sensitive, or the feature or integration branch for a
production-sensitive one; production-sensitive projects also watch protected
`main` after each promotion.

## 1. Independent second look (`watch-main`)

Local landing defends against accident rather than deliberate host tampering.
Until server-side enforcement exists, an independent watcher is the check.

Run it on a schedule from an independent, unshared clone with no shared
caches, using the platform's scheduler (cron, systemd timer, launchd, Task
Scheduler, a hosted scheduled job):

- Fetch `LANDING` and verify every new head descends from the last seen head,
  detecting force-pushes and history rewrites. Keep seen commits in private
  refs.
- Run the head's own gate on that head with `--no-reuse`, fully cold, to catch
  unkeyed host drift, flaky tests and bypassed gates.
- Distinguish outcomes by exit status:
  - **Host or prerequisite failure** (low disk, missing runtime or offline
    cache): exit 2, emit no failure report, leave the head pending for retry
    after repair.
  - **Repository regression** (gate failure or rewritten history): exit 1,
    keep per-run immutable logs, emit a structured report and file an issue
    in the project tracker.

## 2. Red-branch protocol

- Before starting, coordinate through the issue tracker and `git worktree
  list` so agents do not duplicate fixes.
- Fix forward only when the fix is obvious and small. Otherwise revert the
  offending landing at once; any agent may revert.
- Close the escape with a regression test that fails on the broken behavior.

## 3. Scheduled depth lane

Heavier non-blocking verification stays outside the fast gate: rotating
randomized seeds, long crash and fault histories, targeted mutation testing,
large conformance, scale and performance campaigns. Every bug found there
becomes a deterministic regression test inside the gate.

## 4. Modular, ephemeral environments

- Every component takes explicit configuration only (no ambient defaults,
  fixed ports or machine-wide singletons), keeps all state under its
  environment directory, reports its build and contract versions, and starts
  standalone.
- Three trivial operations:
  - **Create** an isolated named instance.
  - **Swap** one component build, verifying compatibility at startup.
  - **Reset** from an immutable snapshot under a new lineage identity. State
    flows down from production to UAT and dev, never up.

## 5. One-file local staging

- A fresh agent with documented prerequisites boots the whole system locally
  from one deterministic synthetic run or scenario file and drives every
  capability end to end (open, check, record, gate).
- Small environments start well under a second and cost near zero idle.
  Large environments clone prebuilt images instead of rebuilding per agent.
- Every capability's operations are drivable through staging, and the gate
  replays committed synthetic staging files.

## 6. Semantic release compatibility

- One numeric `vMAJOR.MINOR.PATCH` version across the product.
- Commit immutable synthetic compatibility baselines per supported minor
  release (for example `compatibility/vMAJOR.MINOR.0/...`) and replay them in
  the gate. Never regenerate historical fixtures with new serializers.
- A breaking major ships an executable migration tool verified byte for byte
  in the gate against reviewed before and after fixtures, plus recovery and
  rollback tests.

## 7. Offline, reproducible packaging and evidence

- Build release artifacts from committed `HEAD` only, never a dirty worktree
  or working build directory, offline against locked dependencies, remapping
  source paths so host paths never leak into binaries.
- Produce immutable, content-addressed deliverables (for example a
  digest-pinned OCI image layout, a validated deployment manifest or chart,
  an example config). Write a `release.json` receipt last, recording source
  revision and SHA-256 digests of every input and output; discard incomplete
  builds. Verify outputs with an independent, non-executing inspector.
- Ship a reproducible release evidence pack: capability manifest,
  conformance, fault-model results, primary-restore and projection-rebuild
  verification reported separately, performance baselines and known limits.
  A green badge is not proof of correctness.
- Destructive actions, production deployments and production data resets
  always remain explicitly human-authorized.
