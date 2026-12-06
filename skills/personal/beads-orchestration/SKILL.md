---
name: beads-orchestration
description: Use for any Beads (`bd`) issue workflow in a Beads-backed repository — running a sprint (`/beads-orchestration sprint` makes this session claim one epic, deliver it with up to four subworkers, then release its claims and exit; started in several sessions at once, each takes a different epic), implementing a cohesive delivery package in a worktree, handling PR-review follow-up tasks, reconciling stale worker/PR/worktree state, or creating and decomposing backlog issues. Route to exactly one subskill per task.
metadata:
  owner: tze
  authors:
    - tze
    - OpenAI Codex
    - Claude Fable 5.1
    - Claude Opus 5.5
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-06"
compatibility: Requires bd (beads) CLI v1.3+, git, and a Beads-backed repository. Execution subskills additionally require gh (authenticated), jq, python3, uv, and git worktree support.
---

# Beads Orchestration

Superskill router for Beads issue execution. Five subskills live under
`subskills/`; each is a complete standard skill package (own `SKILL.md`,
`references/`, `scripts/`). Subskills are **not** installed in the global skill
catalog — discover them lazily from this package, and load **at most one**
subskill body per task (a sprint points its subworkers at a second one; they
load it themselves).

## Discover subskills

```bash
PKG="$(dirname "<absolute-path-to-this-SKILL.md>")"
find "$PKG/subskills" -maxdepth 2 -name SKILL.md
rg -n "^name:|^description:" "$PKG"/subskills/*/SKILL.md
```

Resolve every bundled `scripts/` and `references/` path from the absolute
location of the `SKILL.md` the runtime loaded. A dispatched worker's cwd is its
worktree in the target repository, not this package, so a bare relative path
resolves against the wrong tree.

## Routing table

| Task intent | Subskill | Typical trigger |
|---|---|---|
| Run a sprint: claim one epic, deliver it package by package with up to four subworkers, review and land, then release claims, remove merged worktrees and exit. Any number of sessions sprint on one tracker; each takes a different epic. | [subskills/beads-sprint/SKILL.md](subskills/beads-sprint/SKILL.md) | `/beads-orchestration sprint`, "work the backlog", "take the next epic", "keep going until this epic is done", "resume my sprint" |
| Implement one cohesive delivery package (one or several beads); requires anchor ISSUE_ID and WORKTREE_PATH. | [subskills/beads-worker/SKILL.md](subskills/beads-worker/SKILL.md) | Dispatched with a worker contract for one delivery package |
| Process one `pr-review-task` bead: triage threads, report corrections to the implementation owner, attest exact-head merge readiness. | [subskills/beads-pr-reviewer-worker/SKILL.md](subskills/beads-pr-reviewer-worker/SKILL.md) | Dispatched with a `pr-review-task` bead for an open GitHub PR |
| Reconcile stale worker state, PR-review bookkeeping, and orphaned worktrees before dispatching new work. | [subskills/beads-cleanup/SKILL.md](subskills/beads-cleanup/SKILL.md) | Coordinator preflight; recovery after a crashed loop; "clean up stale beads state" |
| Create or decompose backlog issues: features, bugs, epics, grooming, vague ask → actionable beads. | [subskills/beads-writer/SKILL.md](subskills/beads-writer/SKILL.md) | "file beads for X", "break this epic down", backlog grooming |

## Routing rules

- **Sprint vs. worker**: any request to *process the backlog*, own an epic,
  or run unattended routes to the sprint, as does the bare argument `sprint`.
  More throughput is more sprint sessions, not a bigger one. Route to a worker
  subskill only when a sprint or operator has already supplied the worker
  contract (ISSUE_ID, WORKTREE_PATH).
- **Cleanup is a preflight, not a loop**: a sprint invokes it at start;
  route to it directly only for explicit recovery/audit asks.
- **Writer is standalone**: backlog creation needs no worktrees and no
  sprint; it never dispatches execution.
- **Fallback**: if the task is Beads-adjacent but none of the rows fit (e.g.
  one-off `bd` queries, project prioritization), do not load a subskill — use
  plain `bd` commands or a dedicated skill such as `th-projects`
  (project-direction subskill).

## Delivery model

One sprint owns one epic; inside it the delivery unit is a package of cohesive
beads on one branch with one PR and one review, planned ahead with a
`package:<name>` label or formed at claim time. Read
[references/delivery-model.md](references/delivery-model.md) for sprints,
packages, what a PR costs, branch choice, claims, review, evidence and
recovery. This replaces per-bead branch/PR/review ceremonies; it does not
bypass repository integration policy.

## Shared invariants (all subskills)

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
  [work-allocation contract](../th-projects/references/work-allocation.md#governing-contract)
  to establish scope and acceptance; a formal spec is required only where the
  work or repository requires one. Respect existing doctrine/specs and route
  unresolved scope, architecture, trust, or authorization through its real gate.
- **Finish the epic you hold.** A sprint takes the epic nearest completion
  that no live sprint holds
  (`subskills/beads-sprint/scripts/rank_ready_work.py`) and stays on it.
  Reports count merged outcomes and name partial ones; bead and commit counts
  are activity, not delivery, and PRs per closed bead is overhead to explain.
- **The tracker and git are the handover.** A sprint writes no progress or
  handover file. `sprint.py status` rebuilds a resumable picture from claims,
  PR references, worktrees and journals, so it cannot go stale. The only prose
  worth keeping is a decision and its reason, on the bead it concerns.
- **Decide, don't defer.** Engineering-judgment choices are resolved
  autonomously per [`references/decision-autonomy.md`](references/decision-autonomy.md);
  blocking on a human is reserved for its hard-gate list. Load that file before
  filing or reconciling any decision-shaped blocker.
- **Spend tokens like money; cache first.** All subskills follow
  [`references/token-efficiency.md`](references/token-efficiency.md). Lanes
  over fan-out: a subworker stays on its package, and takes the next related one,
  instead of a fresh cold worker per bead. Tracking beads retain individual claims/acceptance; a package shares branch, PR
  and independent review. Also: project JSON through `jq`, route gate
  output to files, run targeted tests before the full gate's one run per tree
  (in the tier the repo's test-scope policy assigns it), and keep one
  model per subworker. Load it once per session before the first `bd`/`gh` query
  loop.
- **Quality gates travel with the work.** `beads-worker` and
  `beads-pr-reviewer-worker` share
  [`references/craft-and-care-gate.md`](references/craft-and-care-gate.md)
  (the repo-defined execution-quality bar) and
  [`references/test-growth-gate.md`](references/test-growth-gate.md) (one gate
  species per behavior, a `Tests: +a ~b -c` delta in every PR). Load them at
  the subskill's first edit or first finding, not at dispatch.
- **Finish on a report, not a question.** A dispatched subskill ends only in
  its defined report (a terminal status, or the shaping writer's returned bead
  text), never mid-task on a plan, a promise, or a "shall I". It decides what
  `references/decision-autonomy.md` lets it decide; only an external or
  hard-gated blocker is reported as blocked. A sprint ends when its epic is
  delivered or has no runnable work left, at an owner stop, or at a tracker
  fault it cannot recover, and always through `sprint.py finish`. Every
  report is written for a reader who has not seen the session.
- **The owner's instructions outrank skill defaults.** A direct instruction
  from the human owner or operator (not a dispatching agent), or the target
  repo's `AGENTS.md` / `CLAUDE.md`, overrides this package's defaults:
  subworker budget, routing, cadence, model tier. It does not lift mutation authority,
  worktree isolation, exact-head review, or the hard gates in
  `references/decision-autonomy.md`. When one of those pauses work, name the
  rule and its file in the report.

## When `bd` itself misbehaves

On any unexpected `bd` error (connection failures, unknown flags, refused
mutations, weird exit states), consult
[`references/known-errors.md`](references/known-errors.md) **before**
debugging from scratch — it catalogs known errors, deprecations, and
workarounds. Search it instead of reading it whole: run
`rg -i -n '<distinctive error text>' <this package>/references/known-errors.md`,
then read only the matching section (fall back to skimming the headers via
`rg -n '^##' …` if the search misses). If you hit a rough edge that is not
listed, append an entry after resolving it: that file is this skill's
persistent memory, and an unrecorded fix gets re-debugged by the next session.
