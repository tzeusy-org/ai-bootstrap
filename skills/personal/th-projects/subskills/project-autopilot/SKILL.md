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

Use only on explicit invocation. Ordinary “work the backlog” stays with
[beads-sprint](../beads-sprint/SKILL.md). Requires its environment and uv.

- `/thp autopilot` works through eligible outcomes in this session.
- `/thp autopilot --cycles 4 --until "the sample import round-trips"` stops
  at the first bound reached.
- `/th-projects autopilot --implementation-first` exhausts ready implementation
  in scope before expanding specs. All three options combine.

## Set scope and budget

Reject unknown options, nonpositive or fractional counts and empty goals
before writes. Read project instructions, accepted direction, live work and
[decision rules](../../references/decision-autonomy.md). Define observable
acceptance. Restrict work to the requested goal and its dependencies. Preserve
all holds on code, specs and publication. Read the [execution rules](../../references/beads-execution.md)
before tracker writes.

Check acceptance and remaining budget before claiming and after every move.
An achieved goal or exhausted budget needs no new work. Charge one cycle at
the start of each sprint or spec round, including unsuccessful attempts.
On interruption, reconcile the ordinary handover with sprint status. Resume
the charged move once, including any outstanding checkpoint. If the remaining
budget is unknown, recover it before further dispatch. Keep no new ledger.

## Choose one move

Finish eligible work in flight first. Prefer implementation for the current
outcome. Resolve a proven contract gap before unrelated work unless
`--implementation-first` applies. Load only the chosen workflow.

- **Deliver one epic or standalone package.** Follow beads-sprint. Name the
  eligible epic with `start --epic <id>`. For standalone work, check the
  rank first since bare `start` claims a free epic. If that would exceed
  scope, defer this package. Verify the returned epic or intended loose mode
  before dispatch. On mismatch, including a named claim returning loose,
  follow sprint recovery and `finish` without substituting other work.
  Review, verify and land under normal rules. Return after `finish` before
  chaining. Only integrated acceptance counts as delivered.
- **Answer one blocking spec question.** Show a missing decision or failing
  scenario. Check existing work and try narrowing first. Skip this move if
  a known hold alone blocks delivery. Route drift to [concretization](../spec-concretization/SKILL.md)
  and new scope to [feature request](../project-feature-request/SKILL.md).
  Research inline unless independence or context isolation warrants up to
  four [right-sized lanes](../../references/token-efficiency.md#model-right-sizing).
  Assign distinct questions. Reconcile evidence, ownership, shared interfaces
  and test costs before writing. No change is valid. Use [direction](../project-direction/SKILL.md)
  only for approved work needing planning.

Reuse pending decisions through [questionnaire](../user-questionnaire/SKILL.md).
Continue independent work. Never retry a blocked move on unchanged inputs.
After a spec round, freeze additive rounds until implementation advances,
including across handovers. Stop when no eligible move remains.

## Correct course

At entry and after each move, exercise the shortest user path or inspect
current test evidence. Ask what would break without the added instructions,
guards or requirements. Compare reading and testing costs with demonstrated
behavior. If process grew without unlocking delivery, challenge it now.

Apply [autopilot cadence](../compact/references/cadence.md#autopilot)
with the [checkpoint helper](scripts/checkpoint.py). Run only the highest
applicable depth once, even at the cycle limit. Preserve pending decisions
and owner gates. [Compact](../compact/SKILL.md) owns the cuts.

Report what now works and how it was verified. Include cycles used and left,
deliveries since review, cuts, unresolved friction, holds, any spec freeze
and the next eligible move or stop reason in the usual handover.
