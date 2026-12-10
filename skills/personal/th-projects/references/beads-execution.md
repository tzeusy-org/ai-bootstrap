# Beads execution contract

Shared by the five Beads subskills of this package (`beads-sprint`,
`beads-worker`, `beads-pr-reviewer-worker`, `beads-cleanup`, `beads-writer`).
Read it once per session before the first tracker mutation or dispatch.

Resolve every bundled `scripts/` and `references/` path from the absolute
location of the `SKILL.md` the runtime loaded. A dispatched worker's cwd is its
worktree in the target repository, not this package, so a bare relative path
resolves against the wrong tree.

## Delivery model

One sprint owns one epic; inside it the delivery unit is a package of cohesive
beads on one branch with one PR and one review, planned ahead with a
`package:<name>` label or formed at claim time. Read
[delivery-model.md](delivery-model.md) for sprints, packages, what a PR costs,
branch choice, claims, review, evidence and recovery. This replaces per-bead
branch/PR/review ceremonies; it does not bypass repository integration policy.

## Invariants

- During a sprint, its lead is the **sole mutation authority** for the
  canonical lifecycle state (`bd create/update/dep/close`) of the beads it
  holds, under its own `--actor` id; subworkers and cleanup report instead of
  mutating. Sprints never mutate each other's beads. The standalone
  beads-writer may create/update/depend backlog items during explicit
  authoring, but hands mutation authority to the sprint once execution starts.
- Implementation worktrees use `.worktrees/parallel-agents/<anchor>` on
  `agent/<anchor>`; independent review snapshots use `review/<review-id>`.
- `.beads/` is Dolt-backed and gitignored — never commit it to code branches.
- **Build artifacts follow the package.** Reuse one target across package commits.
  Retain receipts needed for evidence/recovery, then delete retired build targets
  after verified completion or published handoff. A PR opening or one member
  closing is not permission to delete unfinished or unpublished package work.
- bd has no `--rig` flag: target another project with `bd -C <path> …`.
- **Execute the governing contract.** Use the proportional
  [work-allocation contract](work-allocation.md#governing-contract)
  to establish scope and acceptance; a formal spec is required only where the
  work or repository requires one. Respect existing doctrine/specs and route
  unresolved scope, architecture, trust, or authorization through its real gate.
- **Finish the epic you hold.** A sprint takes the epic nearest completion
  that no live sprint holds
  (`../subskills/beads-sprint/scripts/rank_ready_work.py`) and stays on it.
  Reports count merged outcomes and name partial ones; bead and commit counts
  are activity, not delivery, and PRs per closed bead is overhead to explain.
- **The tracker and git are the handover.** A sprint writes no progress or
  handover file. `sprint.py status` rebuilds a resumable picture from claims,
  PR references, worktrees and journals, so it cannot go stale. The only prose
  worth keeping is a decision and its reason, on the bead it concerns.
- **Decide, don't defer.** Engineering-judgment choices are resolved
  autonomously per [`decision-autonomy.md`](decision-autonomy.md);
  blocking on a human is reserved for its hard-gate list. Load that file before
  filing or reconciling any decision-shaped blocker.
- **Spend tokens like money; cache first.** All subskills follow
  [`token-efficiency.md`](token-efficiency.md). Lanes
  over fan-out: a subworker stays on its package, and takes the next related one,
  instead of a fresh cold worker per bead. Tracking beads retain individual claims/acceptance; a package shares branch, PR
  and independent review. Also: project JSON through `jq`, route gate
  output to files, run targeted tests before the full gate's one run per tree
  (in the tier the repo's test-scope policy assigns it), and keep one
  model per subworker. Load it once per session before the first `bd`/`gh` query
  loop.
- **Quality gates travel with the work.** `beads-worker` and
  `beads-pr-reviewer-worker` share
  [`craft-and-care-gate.md`](craft-and-care-gate.md)
  (the repo-defined execution-quality bar) and
  [`test-growth-gate.md`](test-growth-gate.md) (one gate
  species per behavior, a `Tests: +a ~b -c` delta in every PR). Load them at
  the subskill's first edit or first finding, not at dispatch.
- **Finish on a report, not a question.** A dispatched subskill ends only in
  its defined report (a terminal status, or the shaping writer's returned bead
  text), never mid-task on a plan, a promise, or a "shall I". It decides what
  `decision-autonomy.md` lets it decide; only an external or
  hard-gated blocker is reported as blocked. A sprint ends when its epic is
  delivered or has no runnable work left, at a `COMPACTION DUE` pause between
  delivered epics, at an owner stop, or at a tracker fault it cannot recover,
  and always through `sprint.py finish`. Every
  report is written for a reader who has not seen the session.
- **The owner's instructions outrank skill defaults.** A direct instruction
  from the human owner or operator (not a dispatching agent), or the target
  repo's `AGENTS.md` / `CLAUDE.md`, overrides these defaults:
  subworker budget, routing, cadence, model tier. It does not lift mutation authority,
  worktree isolation, exact-head review, or the hard gates in
  `decision-autonomy.md`. When one of those pauses work, name the
  rule and its file in the report.

## When `bd` itself misbehaves

On any unexpected `bd` error (connection failures, unknown flags, refused
mutations, weird exit states), consult [known-errors.md](known-errors.md)
**before** debugging from scratch. Search it instead of reading it whole: run
`rg -i -n '<distinctive error text>' <this package>/references/known-errors.md`,
then read only the matching section (fall back to `rg -n '^##' …`). If you hit
a rough edge that is not listed, append an entry after resolving it: that file
is this package's persistent memory of the tracker.
