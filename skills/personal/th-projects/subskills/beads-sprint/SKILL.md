---
name: beads-sprint
description: Use when this session should deliver Beads work unattended — claim one epic, drive it to its acceptance package by package with up to four subworkers, review and land each PR, release its claims and remove merged worktrees, then take the next free epic until none can run. Started in several sessions at once, each holds a different epic. Also use to resume or cleanly end a sprint.
metadata:
  owner: tze
  authors:
    - tze
    - OpenAI Codex
    - Claude Fable 5.1
    - Claude Opus 5.5
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-11"
compatibility: Requires a Beads-backed repository with `bd` v1.3+ (`parent` on list rows, `bd epic status`, `--if-assignee`), `uv`, `git`, an authenticated `gh`, `jq`, git worktree support, native subagents, and network access for `gh` PR operations.
---

# Beads Sprint

One session, one epic at a time, each driven to its acceptance. The sprint
lead claims an epic, allocates its work as delivery packages to at most four
subworkers, performs every lifecycle write for them, lands what passes
independent review, and releases everything on the way out. Between delivered
epics it runs `shape-scan.sh` and pauses with `COMPACTION DUE` if `OVERGROWN`
or after 2 delivered epics (unless overridden); otherwise it takes the next
free epic. An open PR, a CI run or a failed gate is work to carry
through, not a place to stop; the session ends only at a documented
[session end](references/sprint-cycle.md#session-end) condition. It replaces the lane-pool coordinator and the self-paced looper:
parallel throughput comes from starting more sessions, each on its own epic,
not from one session juggling several at once.

Use for `/th-projects sprint`, "work the backlog", "take the next
epic", "finish this epic", "resume my sprint". A subworker handed a package
uses [beads-worker](../beads-worker/SKILL.md); backlog authoring routes to
[beads-writer](../beads-writer/SKILL.md), recovery-only to
[beads-cleanup](../beads-cleanup/SKILL.md).

## Run it

```bash
SPRINT="uv run <this package>/scripts/sprint.py"
$SPRINT start  --repo-root "$REPO_ROOT" --runtime claude      # prints sprint_id, epic, state_dir
$SPRINT status --repo-root "$REPO_ROOT" --id "$SPRINT_ID"     # the handover, rebuilt on demand
$SPRINT finish --repo-root "$REPO_ROOT" --id "$SPRINT_ID"     # always, on every exit path
```

Then follow [the sprint cycle](references/sprint-cycle.md) until the epic is
delivered or at a frontier, `finish`, and `start` again for the next epic.
When invoked by project-autopilot, return after one epic or standalone
package as described under [Next epic](references/sprint-cycle.md#next-epic). Its
[Drive](references/sprint-cycle.md#drive) section lists what is not a reason
to stop, and [session end](references/sprint-cycle.md#session-end) the only
reasons that are. `start --id "$SPRINT_ID"` resumes an interrupted sprint;
never start a second session under a live id.

## Contract and reading order

0. [Beads execution contract](../../references/beads-execution.md): mutation
   authority, worktree layout and the gates every Beads subskill shares.
1. [Shared delivery model](../../references/delivery-model.md): sprints, planned
   packages, what a PR costs, packets, claim journal, evidence and acceptance.
2. [Sprint cycle](references/sprint-cycle.md): the loop from epic claim to the next epic.
   Start here after the shared model; load the rest only for the step that
   needs it.
3. [Delivery steps](references/delivery-steps.md): owner merge hold, PR
   reconciliation (Step 0), packet slots, review, landing and per-member
   closure, in the detail the cycle points to.
4. [Runtime and safety](references/runtime-and-safety.md): actor identity,
   liveness, guarded adoption, model selection and bounded waits.
5. [Epic coordination](references/epic-coordination.md): shared prerequisites.
   [Early verification](references/adversarial-verifier.md): starting the one
   independent review before the diff is final.
6. [Commands](references/commands.md): CLI lookup and session completion.

The lead's tracker id is its `SPRINT_ID`; it keeps the `coordinator:` prefix
and `beads.coordinator.*` registry keys that live trackers and peers recognise.
Claim with atomic `--claim`, pass `--actor "$SPRINT_ID"` on every write, and
never mutate another live sprint's claims. Multi-bead packages use the shared
helper and journal, kept in the sprint's `state_dir` as `<anchor>.delivery.json`
and `<anchor>.journal.json` so `finish` can release them. Dispatch native
subagents with absolute skill paths and concise packet locators; require the
worker bootstrap proof before any edit. Never commit Dolt-managed `.beads/`
files, run production actions without authority, or bypass a repository gate.

## Executable consumers

- [sprint.py](scripts/sprint.py) starts (atomic epic claim), reports status,
  removes merged worktrees, and finishes (releases claims, deregisters).
- [rank_ready_work.py](scripts/rank_ready_work.py) ranks the epic's
  work against this session's own budget, admits planned packages as units and
  reviews first. Pass the Step 0 normalization file; `queue` is executable
  order, `candidates` diagnostic only.
- [check_packet.py](scripts/check_packet.py) reports per bead whether the packet
  slots are filled (structure only, never semantic readiness).
- [sprint_registry.py](scripts/sprint_registry.py) is the registry
  writer and shared liveness reader; do not hand-write registry expiries.
- [normalize_pr_review_state.py](scripts/normalize_pr_review_state.py) reports
  canonical anchor/review associations and terminal-state recommendations.
- [review_relation_graph.py](scripts/review_relation_graph.py) validates relations
  without I/O; partial relation/inventory evidence permits no mutation.

Target trackers using `bd -C /absolute/repo` on every command when outside that
repo. A bead prefix does not route across databases. Search
[known errors](../../references/known-errors.md) for unexpected errors, append
confirmed new fixes there, and apply [decision autonomy](../../references/decision-autonomy.md)
when a blocker is actually an engineering choice. Use
[token efficiency](../../references/token-efficiency.md) for projected output
and reuse of evidence rather than repeated full scans.
