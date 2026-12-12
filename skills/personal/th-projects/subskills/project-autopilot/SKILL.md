---
name: project-autopilot
description: >
  Use for explicit /thp autopilot or /th-projects autopilot requests to alternate
  delivery, focused specification and recurring compaction toward an outcome.
metadata:
  owner: tze
  authors: [OpenAI Codex]
  status: active
  last_reviewed: "2026-12-12"
---

# Project autopilot

Requires the th-projects Beads sprint environment and uv.

`/thp autopilot [--cycles N] [--until "observable outcome"] [--implementation-first]`

Run in the current session. A cycle is one sprint (one epic or one standalone
package) or one focused spec round, including its checks and any compaction.
Count attempts even at a frontier. When supplied, validate a positive cycle
count and a nonempty goal before mutation. Stop at the first bound reached. Without bounds, work
until eligible outcomes run out. Never schedule another session implicitly.

## Establish the boundary

Read the project's instructions, accepted direction, live work and
[decision rules](../../references/decision-autonomy.md). Identify the next
user-visible result and how to demonstrate it. Check the goal before claiming
work and after each cycle. An already satisfied goal needs no cycle. Restrict
ranking to the goal and its dependencies. A hold on code, specs or publication
survives invocation. Use the [shared execution rules](../../references/beads-execution.md)
before tracker writes. Keep counters and evidence in session context and the
ordinary handover. Resume from that evidence, current tracker and sprint status.
Never reset an interrupted budget or add a project ledger.

## Choose one move, then rank again

1. Finish eligible work in flight first. Prefer runnable implementation for
   the current outcome. If a concrete contract gap blocks it, resolve only
   that gap before unrelated work. With `--implementation-first`, exhaust
   **all** eligible ready implementation in scope before expanding specs.
2. **Deliver** via [beads-sprint](../beads-sprint/SKILL.md). Select a scoped
   epic with `start --epic <id>` or a scoped standalone package in loose mode.
   Never let automatic selection pick unrelated work. Follow the normal claim,
   review, verification, landing and `finish` rules. Return here before chaining.
   Verify acceptance against the integrated result. A pending PR is pending.
3. **Specify** only when the next authorized delivery needs an answer.
   If an existing hold is the only obstacle, skip this round. Show
   a failing scenario or missing decision, check existing requirements and
   open work, and try narrowing or deleting first. Reconcile drift through
   [concretization](../spec-concretization/SKILL.md), route new scope through
   [feature request](../project-feature-request/SKILL.md). Limit research to
   one outcome with up to four isolated lanes when independence or context
   demands it. Give each a distinct question and evidence boundary. The lead
   reconciles ownership, shared contracts, contradictions and test cost before
   any write. No change is valid. Use [direction](../project-direction/SKILL.md)
   for approved work that needs planning. No speculative backlog replenishment.
4. Park a human-dependent branch via [questionnaire](../user-questionnaire/SKILL.md)
   and continue independent eligible work. Reuse outstanding questions. Never
   interpret silence as approval.

## Correct course automatically

At entry and after every move compare the accepted baseline with the current
tree. Run the [shape scanner](../project-shape/scripts/shape-scan.sh) on the
repo root. Save its complete successful stdout outside the repo temporarily.
Use [checkpoint.py](scripts/checkpoint.py) to choose the minimum review depth.

```bash
uv run "$AUTOPILOT/scripts/checkpoint.py" "$scan" --delivered "$delivered"
# Optional: --reviewed "$prior_scan" --spec-growth --milestone
```

`AUTOPILOT` is this skill directory. Count delivered sprints since the last
completed pass, including earlier invocations. Reconstruct from the normal
handover and completed sprint evidence since `last-compaction`. If prior work
is evident but the count is lost, do one governance pass. Use `--spec-growth` for
new obligations, instructions, guards or process even if line counts fell.
Use `--milestone` once at milestone close. Supply a reviewed **post-pass** scan
only for the same project, scanner and assessed findings. Verify ancestry and
inspect the diff from the recorded `last-compaction` revision before reuse.
Across sessions, reconstruct that scan from a temporary clean checkout of
the reviewed revision when possible. Changed causes at equal counts need
fresh assessment. If uncertain omit the
baseline. For missing or invalid scans inspect the changed surface manually
and repair the scan before relying on it. Run this decision once per move,
never recursively on a post-pass scan. Remove temporary scans and checkouts
on exit. Under autopilot this cadence replaces standalone trigger selection.
Compact retains authority over every cut.

- **check** every time. Exercise the shortest user path or inspect its latest
  test. Compare delivered behavior with added requirements, uncited promises,
  agent reading burden, guard/test cost and time spent on process. Challenge
  one addition by asking what would break if removed. A green scan cannot
  clear demonstrated friction. Escalate drift or growth to governance and
  repeated friction, dark code or high apparatus cost to full.
- **governance** after two deliveries, spec growth or newly unproven work.
  Run one [compact](../compact/SKILL.md) governance pass scoped to the causes
  and changed surface. **full** at milestone close, new/worse overgrowth or
  explicit COMPACTION DUE. Run `compact --full` once. Higher depth subsumes
  lower. Complete this checkpoint even at a cycle limit. Only a completed
  pass resets the delivery count. Rescan after cuts.
- Preserve compact's direct-cut boundaries, owner review and pending Cut
  Sheet. Reuse the packet for assessed findings, never reissue it or erase
  unresolved items. A stable warning cannot trigger an endless cleanup loop
  or cancel periodic review. If review is blocked, report it, keep the count
  and allow only independent work consistent with the hold.

**Brake on drift.** After a spec round require a newly runnable delivery,
a verified correction or a specific external blocker. Freeze further additive rounds until implementation advances. Carry this
freeze across handovers, including a fresh invocation on unchanged inputs.
If process grew without unlocking work, include it in this move's review.
Do not run a second pass.
Never repeat a failed action against unchanged inputs. If no independent
move remains, stop with the concrete blocker. Never count documents, scans,
commits or closed tickets as product progress.

Report the demonstrated outcome, evidence, cycles used, remaining budget,
deliveries since review, cuts or unresolved friction, pending decisions
and the next eligible move or stop reason in the usual handover.
