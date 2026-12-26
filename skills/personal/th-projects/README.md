# th-projects

Superskill for spec+vision-driven project governance: establish a project's
knowledge architecture (five pillars), funnel feature requests into spec
deltas, audit repo health, plan direction from specs, and execute the plan
through a Beads tracker.

**[`SKILL.md`](SKILL.md) is the only routing authority** — start there. This
README is a signpost for humans browsing the repo, nothing more.

## Layout

| Path | What it is |
|------|------------|
| `SKILL.md` | Router: lifecycle, routing table, shared invariants |
| `subskills/project-shape/` | Five-pillar knowledge architecture (bootstrap/audit) |
| `subskills/project-feature-request/` | Idea funnel → signed-off spec delta; amendment mode |
| `subskills/project-review/` | Scored repo health audit |
| `subskills/adversarial-subagent-review/` | Independent cross-domain review (ASR) |
| `subskills/spec-concretization/` | Bidirectional spec↔code reconciliation: vision-gated specs for code-ahead behavior, backlog-reconciled plan for spec-ahead requirements |
| `subskills/project-direction/` | Prioritized spec-driven work plan; milestone synthesis |
| `subskills/relentless-vision-pursuit/` | Recurring doctrine-grounded pursuit of the project's ideal |
| `subskills/compact/` | Recurring subtraction over governance, apparatus/CI tax, dark TTL (>30d), and backlog entropy |
| `subskills/user-questionnaire/` | Vetted asynchronous owner-decision packets and signoff walkthroughs |
| `subskills/progress-dashboard/` | Session-owned progress workspace, background usage/agent overview, and asynchronous steering |
| `subskills/project-autopilot/` | Opt-in delivery and spec cycles with periodic compaction and a stop on stalled progress |
| `subskills/beads-sprint/` | One session claims one epic, drives it to completion with up to four subworkers, then takes the next |
| `subskills/beads-worker/` | Implements one dispatched delivery package in a worktree |
| `subskills/beads-pr-reviewer-worker/` | Independent exact-head PR review for a dispatched review bead |
| `subskills/beads-cleanup/` | Read-only reconciliation of stale claims, PRs, packages and worktrees |
| `subskills/beads-writer/` | Backlog authoring and planned delivery packages |
| `references/beads-execution.md` | Invariants shared by the Beads subskills |
| `references/delivery-model.md` | Sprints, packages, PR sizing, claims, evidence and recovery |
| `scripts/delivery_package.py` | Journalled package plan/claim/recover/release helper |
| `references/spec-format.md` | Shared OpenSpec file contract (IDs, headings, test tagging) |
| `references/work-allocation.md` | Shared cohesive-bead, ownership, overhead, and discovery-triage contract |
| `scripts/spec-trace-check.py` | Mechanical spec-traceability validator (`uv run`) |
| `scripts/validate-th-projects.sh` | Package self-test — run after any change here |
| `tests/fixtures/` | Regression fixtures consumed by the validator |

Subskills are internal: `bootstrap.sh` prunes `subskills/` on install so only
the router enters a tool's global skill catalog.
