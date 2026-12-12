---
name: th-projects
description: >
  Use for project-level engineering governance and its Beads (`bd`) execution:
  bootstrap or audit the doctrine/spec/topology/standards shape; concretize or
  amend one feature spec; reconcile specs and implementation both ways; audit
  repo health; prioritize work; synthesize milestones; run a recurring
  vision-pursuit; compact governance; collect vetted owner decisions; write or decompose backlog
  beads; run /thp autopilot for adaptive delivery, specs and compaction; or
  run /th-projects sprint (one epic at a time, up to four subworkers).
  Triggers: "project shape", "what should we work
  on next", "spec this feature", "the spec is wrong", "review this project",
  "does code match the spec", "what's the next milestone", "run the vision
  pursuit", "walk me through the blocked decisions", "give this session a
  dashboard", "file beads for X", "break this epic down", "work the backlog",
  "take the next epic", "clean up stale beads state", "compact this project".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - Claude Fable 5.1
    - OpenAI Codex
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-12"
compatibility: Subskill scripts require bash, git, grep, find, and uv; project-shape uses uv for fail-closed YAML validation. project-direction additionally assumes the bd (beads) CLI and an OpenSpec-capable environment for changeset synthesis. The Beads subskills require bd v1.3+, git worktrees, jq, an authenticated gh and native subagents.
---

# TH Projects

Superskill router for spec-driven project governance and its execution. One opt-in orchestrator, seven
lifecycle subskills, five Beads execution subskills and two cross-cutting
progress/owner transports live under `subskills/`; each is a
complete standard package. Subskills **not** in global catalog — discover lazily
here, load **at most one** subskill body per task. A subskill may route you to a
sibling (e.g. project-review runs project-shape's scanner; a sprint points its
subworkers at beads-worker); follow that link from the subskill, not here.

One lifecycle; the Beads subskills carry out its planned work:

1. **Shape** — set normative baseline: what project believes, how designed,
   what must be built, where things live, engineering bar for changing it.
2. **Feature request** — run one concrete proposal through idea funnel against
   baseline → signed-off spec delta.
3. **Review** — audit implementation vs baseline + generic health criteria
   → confirmed findings.
4. **Concretize** — exhaustive spec↔code reconciliation, both directions:
   code ahead → drafted specs judged against doctrine before they land;
   spec ahead → unmet requirements reconciled with the backlog, then all
   remaining work planned.
5. **Direction** — baseline + spec deltas + findings → prioritized, spec-linked
   work plan; hand execution to beads. Before a project's *first* spec, its
   launch gate judges whether goals and requirements are settled enough to
   specify from.
6. **Pursuit** — recurring generative loop against the baseline's ideal:
   vision-claim ledger + in-use audit + sequential surface audits + ideation
   lenses → ranked moves, claim and tier-board movement, closure gate,
   ungated work plan; pursued moves re-enter via feature request.
7. **Compact** — recurring subtraction: measure shape and apparatus tax, apply
   dead-weight and rent-check tests, delete dead governance directly, and send
   low-rent specs/guards, dark code (>30d), stale epics/PRs, over-built
   architecture, and over-defensive UX invariants to an owner Cut Sheet.

**Execution** turns the plan into merged work in a Beads tracker: the writer
files beads, a sprint delivers one epic at a time and has anything of medium
complexity or above independently reviewed, workers act only when dispatched, cleanup reconciles what crashed. All five share
[`references/beads-execution.md`](references/beads-execution.md); read it
once before the first tracker mutation. It routes to the
[delivery model](references/delivery-model.md) (sprints, packages, what a PR
costs), the worker and reviewer gates
([craft-and-care](references/craft-and-care-gate.md),
[test growth](references/test-growth-gate.md)) and the
[`bd` known errors](references/known-errors.md).

**Questionnaire** crosses that lifecycle only at hard human gates. It
accumulates, independently reviews, presents, and records owner decisions; it
does not create doctrine, specs, priorities, or implementation authority.

**Progress dashboard** gives any running workflow a reusable local progress
workspace, agent/usage overview and asynchronous steering surface. Scripts handle
rendering and telemetry without model refresh cycles. It observes the owning
workflow; formal decisions still use questionnaire and its real authority gates.

VISION is a **continuous constraint**, not a one-time gate: proposal, spec,
allocation, implementation discovery, reconciliation, and milestone closeout
must still serve cited doctrine. Implementation discoveries re-enter at the
earliest affected feature-request gate; milestone closeout returns uncovered
mandates to direction's **milestone synthesis**. The lifecycle stops only at a
hard human gate or when the approved spec is achieved and verified.

## Discover subskills

```bash
PKG="$(dirname "<absolute-path-to-this-SKILL.md>")"
find "$PKG/subskills" -maxdepth 2 -name SKILL.md
rg -n "^name:|^description:" "$PKG"/subskills/*/SKILL.md
```

## Routing table

| Task intent | Subskill | Typical trigger |
|---|---|---|
| Bootstrap or audit the project's knowledge architecture (a vision and tested specs first; legends-and-lore, lay-and-land, craft-and-care on a trigger); decide where an idea should be documented; generate a layman overview. | [subskills/project-shape/SKILL.md](subskills/project-shape/SKILL.md) | "set up project structure", "bootstrap docs", "where should this go", "audit documentation health" |
| Concretize ONE fuzzy feature/project request into a signed-off spec delta: motif, doctrine gate, topology placement, design sketch, WHEN/THEN scenarios. Also amendment mode: fix a spec found wrong/ambiguous mid-implementation. | [subskills/project-feature-request/SKILL.md](subskills/project-feature-request/SKILL.md) | "I want to add X", "spec this feature", "turn this idea into requirements", "what would it take to build X", "the spec is wrong" |
| Decide what to work on next; evaluate competing priorities; check roadmap alignment; turn approved specs into a prioritized beads work plan. Also the vision-generative modes when nothing is proposed: milestone synthesis (derive work doctrine already implies) and ideation (brainstorm new feature candidates grounded in doctrine); and the launch gate, which judges whether goals and requirements are settled enough to author a project's first specs. | [subskills/project-direction/SKILL.md](subskills/project-direction/SKILL.md) | "what's highest leverage", "what should we work on next", "break this down", "is this roadmap aligned", "what's the next milestone", "brainstorm features for this project", "are we ready to write specs" |
| Repo-wide health audit: code quality, reliability, security, docs, maintainability — scored, evidence-based, with a planning handoff packet. | [subskills/project-review/SKILL.md](subskills/project-review/SKILL.md) | "review this project", "audit the codebase", "assess project health" |
| Exhaustive bidirectional spec↔code reconciliation. Code ahead of spec → draft requirements, vision-gate them, land `serves` as bookkeeping, owner-gate the rest. Spec ahead of code → reconcile every unmet requirement against open/closed beads, plan all remaining work. Audit mode for the read-only question. Idempotent re-runs. | [subskills/spec-concretization/SKILL.md](subskills/spec-concretization/SKILL.md) | "reconcile spec vs implementation", "does code match the spec", "what's implemented but undocumented", "what's specified but not built", "plan the work to finish the spec" |
| Recurring generative pursuit of the project's ideal: vision-claim ledger and in-use audit against the null alternative, lane-sequenced audits of every surface against the applicable bar + vision-grounded ideation lenses → ranked move list, claim and tier-board movement across runs, closure gate, immediately runnable work plan (only doctrine-amendment, contract and taste-gated moves held). | [subskills/relentless-vision-pursuit/SKILL.md](subskills/relentless-vision-pursuit/SKILL.md) | "run the vision pursuit", "what's the next best step toward the vision", "relentlessly improve this project", "audit the whole project against the ideal", "have we done all we can toward the vision" |
| Recurring compaction of governance and apparatus: measure shape and tax, apply dead-weight + rent-check tests, delete dead docs directly, and Cut-Sheet low-rent specs/guards, dark code (>30d), stale epics/PRs, zero-based spec excess, and over-defensive UX defects. | [subskills/compact/SKILL.md](subskills/compact/SKILL.md) | "compact this project", "compact --full", "run the curation round", "what docs can we delete", "the scan says OVERGROWN", "COMPACTION DUE" |
| Accumulate genuine hard owner gates into a local asynchronous packet, independently vet each problem scope and recommendation, publish it as a local web form (scripted, prints a URL), ingest the owner's asynchronous answers, walk the owner through one decision at a time, or route recorded signoffs through the canonical owning workflow. Pursuit, compact, greenfield-parity, and spec-concretization runs end here with their owner dossier. | [subskills/user-questionnaire/SKILL.md](subskills/user-questionnaire/SKILL.md) | "prepare decisions for me to review", "review when I wake up", "publish the questionnaire", "ingest my answers", "walk me through blocked decisions", "collect owner signoffs" |
| Publish a session-owned progress workspace and local interactive dashboard for current work, findings, child agents, measured token usage, visuals and durable feedback. Works across workflows without new model wakeups. | [subskills/progress-dashboard/SKILL.md](subskills/progress-dashboard/SKILL.md) | "give this session a dashboard", "show loop progress", "monitor subagents", "steer this run in a browser" |
| Explicitly alternate delivery, focused specs and recurring subtraction within a goal or cycle budget. Leave ordinary sprint and vision pursuit routing unchanged. | [subskills/project-autopilot/SKILL.md](subskills/project-autopilot/SKILL.md) | `/thp autopilot`, `/th-projects autopilot` |
| Run a sprint: claim one epic, drive it to its acceptance package by package with up to four subworkers, review and land, release claims and remove merged worktrees, then take the next free epic until none can run. Any number of sessions sprint on one tracker; each holds a different epic. | [subskills/beads-sprint/SKILL.md](subskills/beads-sprint/SKILL.md) | `/th-projects sprint`, "work the backlog", "take the next epic", "keep going until this epic is done", "resume my sprint" |
| Implement one cohesive delivery package (one or several beads); requires anchor ISSUE_ID and WORKTREE_PATH. | [subskills/beads-worker/SKILL.md](subskills/beads-worker/SKILL.md) | Dispatched with a worker contract for one delivery package |
| Drain one existing `pr-review-task` bead: triage threads, report corrections to the implementation owner, attest exact-head merge readiness. New work files no review bead; its review is an acceptance criterion from `complexity:medium` up. | [subskills/beads-pr-reviewer-worker/SKILL.md](subskills/beads-pr-reviewer-worker/SKILL.md) | Dispatched with a `pr-review-task` bead that already exists |
| Reconcile stale worker state, PR-review bookkeeping, planned packages and orphaned worktrees; read-only. | [subskills/beads-cleanup/SKILL.md](subskills/beads-cleanup/SKILL.md) | Sprint preflight; recovery after a crashed session; "clean up stale beads state" |
| Create or decompose backlog issues: features, bugs, epics, grooming, vague ask → actionable beads, grouped into planned delivery packages. | [subskills/beads-writer/SKILL.md](subskills/beads-writer/SKILL.md) | "file beads for X", "break this epic down", backlog grooming |

## Routing rules

- **Baseline before judgment**: review and direction both consume the shape
  baseline. No shape artifacts at all + real ask is "make this project legible"
  → project-shape, even if user said "review". Doctrine adopted but no specs
  yet + the ask is "can we start specifying" → direction's **launch gate**;
  project-shape *builds* the pillars, the gate judges whether what was built is
  enough to specify from.
- **Audit vs. plan vs. pursue**: review *classifies* (scores, risks, confirmed
  findings); direction *decides* (sequencing, specs, beads); pursuit
  *generates* (gap-to-ideal moves, recurring, orchestrated). "What's wrong
  with this repo" → review. "What to do about it / next" → direction.
  "Relentlessly push this toward its vision" → pursuit. Full review hands off
  to direction inside the subskills.
- **Review vs. concretize**: review *scores* repo health and notes spec
  contradictions it meets; concretization *exhausts* spec↔code and acts on
  both directions. "Does code match the spec?" with no ask to act →
  concretization's audit mode. One already-confirmed drift → direction's
  spec-drift focus; one spec wrong mid-task → feature-request amendment.
- **Feature vs. concretize**: concretize *one* idea or request into a spec
  → feature-request; concretize *the specs against the code* (all specs,
  both directions) → spec-concretization.
- **Feature vs. direction**: one concrete proposal → feature-request; many
  competing priorities or "what next" → direction; no proposal at all and the
  ask is to *invent* candidates → direction (ideation), whose pursued picks
  feed the funnel. A feature request surviving its funnel hands its spec delta
  to direction for sequencing.
- **Compact vs. cleanup vs. pursuit**: compact *subtracts* governance bloat,
  low-rent specs/guards, dark architecture (>30d), stale epics/PRs, and
  over-defensive UX invariants (governance pass by default, `--full` on
  cadence); `beads-cleanup` reconciles crashed claims/worktrees/bookkeeping
  only; `relentless-vision-pursuit` *adds* moves toward the ideal (and gates on
  `compact` when `OVERGROWN` or >2 runs since last compaction).
- **Questionnaire vs. governance**: questionnaire transports already-identified
  hard human gates; it does not decide what should be built or turn ordinary
  engineering judgment into owner work. One fuzzy feature → feature-request;
  competing priorities → direction; tracker mechanics → the Beads subskills.
  Use questionnaire only when asynchronous accumulation, adversarial review,
  walkthrough, or durable signoff recording is the actual task.
- **Progress vs. decisions**: dashboard is ongoing visibility and steering;
  questionnaire is independently vetted formal owner decisions. The dashboard
  never replaces the tracker, changes a gate, or consumes another subskill's
  implementation logic. Workflows may invoke it as a thin optional transport.
- **Scope guard**: single-PR/diff review → `/code-review`, not here.
  Change-level engineering-quality judgment (engineering bar, readability, test
  rigor, dependency hygiene, cruft cleanup, skill reviews, diagrams) →
  `/th-engineering` (project-shape's craft-and-care adopts that bar by
  reference). Backlog mechanics without direction analysis →
  beads-writer. AI-tooling harness hygiene (installed
  skills, dotfiles, snapshot state) → `/th-tooling`.
- **Plan vs. execute**: direction *decides* what to build and hands a plan
  over; it never runs it. Explicit `autopilot` selects project-autopilot even
  with a backlog or unattended goal. Otherwise requests to work a backlog or
  own an epic or run unattended → beads-sprint, as does the bare argument `sprint`. More
  parallel throughput is more sprint sessions, not a bigger one. beads-worker and
  beads-pr-reviewer-worker load only with a dispatch contract (ISSUE_ID,
  WORKTREE_PATH); beads-cleanup is a sprint's preflight, routed to directly
  only for recovery or audit; beads-writer is standalone and never dispatches.
  A one-off `bd` query needs no subskill.
- **Design and engineering bars**: user-facing behavior or interaction contracts
  → `/th-design`; implementation quality, tests, dependencies, diagnosis, docs,
  or diagrams → `/th-engineering`. Load the router only when the concern exists,
  then its one relevant subskill; carry conclusions into the spec or bead rather
  than copying whole skill bodies.
- **Fallback**: project-adjacent but no row fits → answer from router context or
  ask. Do not load a subskill to browse.

## Shared invariants (all subskills)

- Five-pillar shape model (`about/heart-and-soul`, `about/legends-and-lore`,
  `openspec/`, `about/lay-and-land`, `about/craft-and-care`) is the single
  normative vocabulary; subskills must not redefine it. A project navigates
  those pillars through one local `doctrine` superskill — router in
  `.claude/skills/doctrine/SKILL.md`, one navigator per pillar under its
  `subskills/` — never five top-level skills competing for the global catalog.
- Specs are source of truth for work planning; implementation without spec
  coverage is a finding, not a baseline. The OpenSpec file format subskills
  read/write is one shared contract,
  [`references/spec-format.md`](references/spec-format.md) at package root, not
  owned by any single subskill. Its mechanical validator,
  [`scripts/spec-trace-check.py`](scripts/spec-trace-check.py), runs before any
  subagent spends tokens on semantic spec review.
- **Stateful docs state current intent, in present tense.** Doctrine,
  specs, RFCs/design contracts, topology, and standards describe what the
  project *is and intends now* — never a log of how that intent changed.
  Changing a decision rewrites the affected text in place so it reads as if
  it had always said so; no `X decided Y; rectified to Z` streams, dated
  "Update:"/"Correction:" notes, or struck-through prior positions. History
  belongs in git history and/or a dedicated archive folder (`about/archive/`),
  never in the live file; decision records go there too. Open-item lists (the
  ideas ledger, questionnaire packets) hold only entries still open and are
  pruned by the compact subskill.
- Per-change spec sync: an implementation task that changes observable behavior
  amends its governing spec in the same task (feature-request amendment mode).
  Episodic reconciliation is the backstop, never the mechanism.
- VISION/doctrine remains binding after sign-off. Record the baseline commit in
  spec handoffs; if it changed, revalidate affected mandates before allocation
  or resumption.
- Gap, TODO, unknown, and adjacent idea discovery is proactive but never silent
  scope expansion. Classify it as current-spec correction, boundary/design
  change, evidence unknown, new scope, or local debt; route to the earliest
  governing gate and record it durably.
- Work graphs follow
  [`references/work-allocation.md`](references/work-allocation.md): one bead and
  primary agent per cohesive independently verifiable outcome, related beads
  sharing one delivery package where cohesive, and no overlapping ownership.
- **Cache-first orchestration.** Plan and run work as a few long-lived,
  cache-warm sessions that ride autocompaction, not as many fresh subagents.
  A subagent here is justified by independence (adversarial or fresh-context
  review, questionnaire vetting) or by context isolation the lead can't afford,
  never by "it's parallelizable". Canonical rules:
  [`references/token-efficiency.md`](references/token-efficiency.md)
  → "Cache-first execution".
- Autonomy contract — what agents may do without the human:

  | Artifact | Agent may | Human must |
  |---|---|---|
  | Doctrine (`about/heart-and-soul/`) | draft, review, blast-radius sweep | adopt every amendment |
  | Spec delta (proposed behavior) | draft + reconcile changeset | sign off before implementation |
  | Main-spec bookkeeping of [Observed] behavior that serves cited doctrine | edit directly | adopt observed behavior doctrine does not support |
  | Requirement/spec retirement during compaction | prepare Cut Sheet; delete req + coupled code + citing guard in one commit after sign-off (no removal changeset; [`references/spec-format.md`](references/spec-format.md)) | approve Cut Sheet (`Agreed` + `apply_now: true` or direct approval) |
  | Beads/planning graph | generate from approved changeset | approve the changeset it derives from |

- **Run to the gate, not to a plan.** A run ends at a hard human gate (table
  above; full contract in
  [`references/decision-autonomy.md`](references/decision-autonomy.md))
  or at the requested deliverable, verified; never short of it on a plan to
  produce it, a promise, or "shall I proceed". Where a subskill's
  deliverable is itself a plan or report, delivering it is completion.
  Decide reversible engineering choices and record why; finish everything
  that does not depend on a pending owner answer before surfacing the
  question.
- **The owner's instructions outrank skill text.** A direct request from the
  human owner (not a dispatching agent) narrows, reorders, or skips a
  workflow here; it does not lift the safety gates in decision-autonomy.md.
  When a gate in this package makes you pause, name the rule and its file.
- **Deliverables are written for a cold reader.** Reports, handoff packets,
  subagent briefs, and owner questions lead with the outcome in complete
  sentences and define their terms. The terse prose of these skill files is
  a loading-cost choice, not a template for output.
- Every major claim cites evidence, labeled [Observed], [Inferred], or
  [Unknown].
- A questionnaire item is not owner-review-ready until an independent subagent
  has separately passed its problem scope and recommendation against the target
  project's shape and engineering bar. The packet records the decision; it does
  not broaden the authorization granted by it.
- Subskills cross-reference by relative path (`../project-shape/…`) inside this
  package; those paths are package-internal and stable.

## Package maintenance

After changing any subskill, script, or fixture in this package, run
[`scripts/validate-th-projects.sh`](scripts/validate-th-projects.sh) — shell
syntax, project-shape self-tests, fixture invariants, and the spec-trace
fixtures — and fix every FAIL before committing. The Beads subskills and the
delivery helper carry pytest suites: `python3 -m pytest subskills/beads-*/tests
tests/test_delivery_package.py --import-mode=importlib -q` from this directory.
