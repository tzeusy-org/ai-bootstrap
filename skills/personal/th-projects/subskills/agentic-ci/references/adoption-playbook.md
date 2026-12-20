# Adoption Playbook

Four phases, in order. Each ends with an artifact the next phase consumes.
Owner approval sits between Phase 2 and Phase 4.

## Phase 1: Audit

Record findings with evidence labels ([Observed], [Inferred], [Unknown]).

- **Production sensitivity.** Does `main` deploy, hold regulated or customer
  data, or carry availability commitments? Record the verdict and the landing
  target per the applicability table in [the subskill](../SKILL.md). When
  unsure, choose production-sensitive.
- **Stack.** Languages, build system, package managers and lockfiles, test
  frameworks and runners, task runner, existing scripts.
- **Platforms.** Developer and CI operating systems, shells, filesystem
  semantics that the posture depends on: advisory or mandatory file locks and
  handle inheritance, symlink or hard-link support, copy-on-write clones,
  case sensitivity, path length limits, process sandboxing.
- **Offline capability.** Can each package manager install from a local
  cache with hash verification? Is there a local registry or vendor
  directory? Can toolchains be pinned and verified without download?
- **Determinism seams.** Where do tests read real time, randomness, network,
  fixed ports, global paths or shared state?
- **Git and hosting.** Worktree usage, submodules, hosted CI workflows,
  branch protection, required checks, who can push to which branch.
- **Specs and doctrine.** Whether requirements are tracked in-repo (for
  example `openspec/`) and whether `about/craft-and-care/` exists.

## Phase 2: Map

Produce one table mapping each component to this repository's mechanism and
any constraint. Example rows:

| Component | Mechanism here | Constraint or gap |
|---|---|---|
| `land` | e.g. `tools/land` via task runner | landing target, lock primitive |
| `gate` | e.g. `tools/gate` | offline install command, pinned toolchain manifest |
| test runner | e.g. wrapper over the native runner | summary line, discovery reconciliation |
| `test-affected` | e.g. build-graph query | fallback triggers |
| guards | traceability, layering, docs, compatibility, staging replay | metadata source |
| host-tool manifest | e.g. `tools/host-tools.json` | tool-path isolation on each OS |
| dep-cache / test-reuse | store under git common dir | isolation mechanism per OS |
| `watch-main` | independent clone, platform scheduler | tracker for regression reports |
| staging | one synthetic run file | prebuilt images for large envs |
| compatibility | `compatibility/vX.Y.0/` baselines | serializer stability |
| packaging | offline build from `HEAD`, `release.json` | path remapping support |

Flag every invariant the platform cannot meet as-is and propose the
equivalent that preserves the guarantee. Where none exists, list it as an
owner decision; do not ship a weaker silent substitute. Present the
production-sensitivity verdict, the table and the gaps for owner approval.
Existing protected-branch rules stay unless the owner explicitly removes
them.

## Phase 3: Document doctrine and specs first

Write concise, present-tense operational documents before tooling, so humans
and agents share one contract:

- Development principles and landing policy, including the
  production-sensitivity verdict and the tamper-resistance limit, in
  `about/craft-and-care/` per [project-shape](../../project-shape/SKILL.md).
  Record only deviations from `/th-engineering`'s engineering bar.
- Test-suite rules (integrity, concurrency, anti-bloat, curation cadence).
- Executable specs for the gate, landing and runner tooling, following the
  [spec format](../../../references/spec-format.md) when the repository uses
  OpenSpec, so the tooling's own tests cite requirements.

## Phase 4: Build in vertical slices

Each slice lands through the previous ones and must hold every invariant in
its reference before the next starts.

1. **Runner and gate** — clean export, offline checks, anti-false-green
   checks ([landing-and-gate.md](landing-and-gate.md),
   [testing-and-caching.md](testing-and-caching.md)).
2. **Landing** — rebase, squash, trailers, lock, fast-forward push.
3. **Watcher** — cold independent run and exit-status contract
   ([post-landing-and-delivery.md](post-landing-and-delivery.md)).
4. **Affected tests**, then **dep-cache**, then **physically isolated
   test-reuse**.
5. **One-file staging**, then **compatibility baselines**, then
   **reproducible packaging**.

Test the tooling itself against tiny synthetic git repositories created in
per-test temporary directories, with no wall-clock assertions. Cover at
least: dirty and untracked refusal, missing or invalid trailers, rebase
conflict restoring the branch, concurrent landings queuing on the lock, a
no-op gate rejected for lack of a pass marker, `main` advancing during the
gate, a filter matching nothing, a test file running zero cases, and a
previously failing key passing (`FLAKY`). Run each slice's tests on every
supported operating system before declaring the slice done.

Hand the resulting tasks to [beads-writer](../../beads-writer/SKILL.md) when
the project tracks work in Beads.
