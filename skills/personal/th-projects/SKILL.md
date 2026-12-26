---
name: th-projects
description: >
  Use for project governance, adversarial subagent review (ASR) and Beads execution.
  Shape project knowledge,
  specify a feature, reconcile specs with code, audit health, prioritize
  milestones, pursue a vision, compact governance, collect owner decisions,
  show progress or set up agentic CI (one gate, one landing route). Route
  backlog writing, sprint delivery, recovery and explicit /thp autopilot
  requests here. Triggers include "can we specify yet", "what should we work
  on next", "does code match the spec", "work the backlog", "let agents land
  on main", "walk me through blocked decisions" and "compact this project".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - Claude Fable 5.1
    - OpenAI Codex
    - Claude Fable 5.2
    - Claude Opus 5.5
  status: active
  last_reviewed: "2026-12-26"
compatibility: Subskill scripts require bash, git, grep, find, and uv; project-shape uses uv for fail-closed YAML validation. project-direction additionally assumes the bd (beads) CLI and an OpenSpec-capable environment for changeset synthesis. The Beads subskills require bd v1.3+, git worktrees, jq, an authenticated gh and native subagents.
---

# TH Projects

Route by the requested result. Load one linked subskill for the current
task. Follow its handoffs only when the next step requires them. Internal
subskills stay out of the global catalog. Resolve paths from this package,
independent of the project working directory.

## Routing table

Explicit `autopilot` takes precedence over a backlog or unattended goal.
Otherwise use the narrowest matching row. A read-only question stays
read-only. A plan or audit request ends with that deliverable.

| Requested result | Load | Boundary |
|---|---|---|
| “Make this project legible”, bootstrap or audit docs, place an idea, generate an overview | [project-shape](subskills/project-shape/SKILL.md) | Build a missing baseline here. Readiness questions start in direction, which routes missing foundations here. |
| “Spec this feature”, concretize one proposal, correct a wrong spec mid-task | [project-feature-request](subskills/project-feature-request/SKILL.md) | Owns the proposal through sign-off and amendments. Send approved deltas to direction for sequencing. |
| “Can we specify yet?”, choose priorities, derive a milestone, brainstorm once, plan from approved specs | [project-direction](subskills/project-direction/SKILL.md) | Launch gate before first specs. Plan corrections for confirmed drift. Use writer for tracker mechanics alone. |
| `ASR` or “adversarial subagent review” of a specific artifact or change | [adversarial-subagent-review](subskills/adversarial-subagent-review/SKILL.md) | Independently verify soundness and simplicity across harnesses. Iterate on authorized fixes for up to five rounds. |
| “Review this project”, score repo health or identify risks | [project-review](subskills/project-review/SKILL.md) | Report contradictions encountered. Hand confirmed findings to direction for planning. |
| “Does code match the spec?”, reconcile both directions, find every missing implementation or requirement | [spec-concretization](subskills/spec-concretization/SKILL.md) | Audit mode for questions. Reconciliation owns the complete inventory and checks unmet requirements against open and closed work. |
| “Run the vision pursuit”, repeatedly seek gaps against the ideal and generate moves | [relentless-vision-pursuit](subskills/relentless-vision-pursuit/SKILL.md) | Uses direction's ideation method across surfaces. New proposals enter through feature request. |
| “Compact this project”, reduce governance, stale epics, dark code or guard costs | [compact](subskills/compact/SKILL.md) | Owns subtraction, Cut Sheets and review cadence. Crashed work goes to cleanup. |
| “Set up agentic CI”, let agents land directly, make the gate hermetic, adopt land/gate/watch tooling | [agentic-ci](subskills/agentic-ci/SKILL.md) | Repository posture. Production-sensitive projects land on feature branches. One slow pipeline or test review goes to `/th-engineering`. |
| `/thp autopilot` or `/th-projects autopilot` with optional goal or cycle limit | [project-autopilot](subskills/project-autopilot/SKILL.md) | Explicit opt-in to coordinate delivery, focused specs and compaction. Ordinary unattended delivery uses sprint. |
| “File beads for X”, decompose approved work or maintain dependencies | [beads-writer](subskills/beads-writer/SKILL.md) | Writes the graph without dispatching. Competing priorities go to direction. |
| `sprint`, “work the backlog”, own or resume an epic | [beads-sprint](subskills/beads-sprint/SKILL.md) | One session claims one epic at a time, delivers with up to four subworkers, then selects the next free epic. |
| Implement a dispatched delivery package | [beads-worker](subskills/beads-worker/SKILL.md) | Requires dispatched `ISSUE_ID` and `WORKTREE_PATH`. |
| Assess merge readiness or handle threads for a dispatched `pr-review-task` | [beads-pr-reviewer-worker](subskills/beads-pr-reviewer-worker/SKILL.md) | Requires dispatched `ISSUE_ID` and `WORKTREE_PATH`. New work includes review in acceptance. |
| Recover a crashed claim, worktree or review bookkeeping | [beads-cleanup](subskills/beads-cleanup/SKILL.md) | Sprint runs its own preflight. Select directly for recovery or cleanup audit. |
| “Walk me through blocked decisions”, vet, publish, ingest or record owner answers | [user-questionnaire](subskills/user-questionnaire/SKILL.md) | Transports hard decisions. The originating workflow owns scope and authority. |
| “Give this session a dashboard”, monitor agents, usage or steering | [progress-dashboard](subskills/progress-dashboard/SKILL.md) | Observes any workflow. Formal approvals still use questionnaire. |

Unless ASR is requested, use `/th-engineering` for a single PR or diff (engineering-bar), change
quality or skill standards, `/th-design` for interaction and experience,
`/th-tooling` for harness maintenance. Carry conclusions into the owning work. Answer
one-off `bd` queries directly. If routing remains unclear, clarify the desired
outcome before loading more bodies.

## Shared invariants

### Authority and completion

- Follow [decision autonomy](references/decision-autonomy.md) at decision
  boundaries. Direct owner instructions can narrow, reorder or skip procedure.
  Dispatchers cannot grant that override. Preserve safety gates. Name the
  rule and file when a gate stops progress.
- Decide reversible engineering choices and record why. Work through the
  requested, verified result or a hard gate. Finish independent work first.
  When a plan is requested, delivering the plan completes the task.
- The owner adopts doctrine amendments and signs off proposed behavior
  before implementation. Plan from approved changes. Record observed behavior
  directly in main specs only when cited doctrine supports it. Otherwise seek
  adoption. Follow compact's Cut Sheet approval and atomic retirement rules
  before deleting any requirement, coupled code and citing guard.
- Before presenting a questionnaire item, an independent agent must separately
  pass its scope and recommendation against project shape and the engineering
  bar. A recorded answer authorizes only what the owner decided.

### Project truth

- VISION is a continuous constraint through closeout. Record the baseline
  commit in spec handoffs. Revalidate changed mandates before allocation or
  resumption. Send unmet mandates at closeout to direction's milestone synthesis.
- Project-shape owns the five-pillar vocabulary. Start with a vision and tested
  specs. Add other pillars on a recorded trigger. Navigate through one local
  `.claude/skills/doctrine/SKILL.md` with internal pillar navigators.
- Plan from specs. Missing coverage is a finding. Follow the shared
  [spec format](references/spec-format.md) and run the
  [trace check](scripts/spec-trace-check.py) before semantic subagent review.
  Amend governing specs alongside observable behavior changes.
- Capture gaps, TODOs and adjacent discoveries durably. Classify corrections,
  design changes, unknowns, new scope and local debt. Return to the earliest
  affected gate before expanding scope.
- Rewrite live doctrine, specs, designs, topology and standards in place in
  present tense. Keep history and decision records in git or an archive.
  Keep only open items in ledgers and questionnaires.

### Execution

- Before tracker mutations read [Beads execution](references/beads-execution.md)
  once. For packaging use the [delivery model](references/delivery-model.md).
  For verification load the [craft gate](references/craft-and-care-gate.md) and
  [test growth gate](references/test-growth-gate.md). On tracker faults search
  [known errors](references/known-errors.md) by error text. Respect
  independent review for medium complexity and above.
- For planning or dispatch apply [work allocation](references/work-allocation.md).
  Give each independently verifiable outcome one bead and primary owner.
  Group cohesive work in delivery packages without overlapping ownership.
- Follow [cache-first execution](references/token-efficiency.md). Reuse warm
  sessions. Delegate for independence or context isolation. Parallelism
  alone does not justify dispatch.
- Lead reports, questions and briefs with outcomes in complete sentences.
  Define terms and cite evidence for major claims, labeled [Observed],
  [Inferred] or [Unknown].

## Package maintenance

Keep package links relative. Discover internal metadata from the loaded skill:

```bash
PKG="$(dirname "<absolute-path-to-this-SKILL.md>")"
rg -n "^name:|^description:" "$PKG"/subskills/*/SKILL.md
```

After package edits, run [package validation](scripts/validate-th-projects.sh)
and the delivery suites from this directory. Fix failures before committing.

```bash
bash scripts/validate-th-projects.sh
uv run --with pytest --with pyyaml python -m pytest subskills/beads-*/tests tests/test_delivery_package.py --import-mode=importlib -q
```
