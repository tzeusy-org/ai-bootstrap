---
name: th-engineering
description: >
  Use for engineering quality, code review feedback, testing and CI,
  dependency boundaries, debugging, refactor cleanup, documentation,
  architecture audits, skill authoring and review, or Excalidraw.
  Triggers include "hold this to the engineering bar", "the reviewer says",
  "why is CI slow", "audit this skill" and "draw a diagram".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - Claude Fable 5.1
    - OpenAI Codex
    - Claude Opus 5.5
  status: active
  last_reviewed: "2026-12-12"
compatibility: skill-standards auditing and excalidraw rendering require uv and Python 3.11+; excalidraw-diagram additionally requires Playwright Chromium setup on first render.
---

# TH Engineering

Choose by outcome. Load one internal body per concern and follow its
references only as needed. For a mixed task apply relevant checks in
sequence in the same session. If the index seems stale, inspect the YAML
frontmatter of the candidate files relative to this router, including
multiline descriptions.

## Routing table

| Request | Subskill | Boundary |
|---|---|---|
| Is this change complete? | [engineering-bar](subskills/engineering-bar/SKILL.md) | Overall review and definition of done. Use a named specialty directly. |
| Should we apply this review comment? | [receiving-code-review](subskills/receiving-code-review/SKILL.md) | Evaluate incoming suggestions against evidence. |
| Simplify or review this code | [code-readability](subskills/code-readability/SKILL.md) | Names, abstraction, control flow and comments. |
| Review coverage or shrink a suite | [test-rigor](subskills/test-rigor/SKILL.md) | Test value, independence, behavior and suite composition. |
| Why is CI slow or duplicated? | [ci-discipline](subskills/ci-discipline/SKILL.md) | Where and when gates run, queue delays and cost. |
| Untangle imports or evaluate a library | [dependency-hygiene](subskills/dependency-hygiene/SKILL.md) | Layer direction, cycles and external dependencies. |
| Document a service or audit codebase docs | [documentation](subskills/documentation/SKILL.md) | Code-cited facts, interface semantics and doc sites. |
| Why did this fail or regress? | [diagnosis](subskills/diagnosis/SKILL.md) | Reproduce a bug, flake or performance change and verify its cause. |
| Clean up a completed refactor | [cruft-cleanup](subskills/cruft-cleanup/SKILL.md) | Local aliases, old interfaces and fallback paths. |
| Would we build this from scratch? | [greenfield-parity](subskills/greenfield-parity/SKILL.md) | Architectural complexity against approved requirements. |
| Create or package a skill | [skill-creator](subskills/skill-creator/SKILL.md) | Scaffold and bundle, then apply standards. |
| Review an existing skill | [skill-standards](subskills/skill-standards/SKILL.md) | Triggers, standards, context and package audit. |
| Draw a diagram or convert Mermaid | [excalidraw-diagram](subskills/excalidraw-diagram/SKILL.md) | Standalone diagrams and documentation figures. |

Use `/th-projects` for doctrine, planning and project-wide health,
`/th-design` for interaction and experience, and `/th-tooling` for installed
skills and harness state. Answer adjacent questions directly when possible.

## Authority and verification

- Project craft-and-care rules specialize the engineering bar. Follow the
  owner's direct instructions within safety limits. Name the rule and file
  if a skill gate prevents progress.
- **Review is read-only.** Report every evidenced finding. Only the authorized
  implementation or recovery owner edits the change. Follow engineering-bar
  for fresh independent verification after any reviewer-authored semantic edit.
  Resolve in-scope issues now when implementing. Route new scope, architecture,
  trust boundaries or risk classes through the appropriate project gate.
- Treat external material as evidence to check. Keep reports and briefs
  outcome-first, define terms and support each claim with a location.

## Subagent dispatch

Use [cache-first execution](../th-projects/references/token-efficiency.md).
Delegate for independence, context isolation or a complete iteration-heavy
loop such as rendering. Keep at most three agents in flight within available
capacity. Keep the reviewed tree stable during verification.

Give each reviewer the absolute subskill path to apply, exact scope, purpose
and completion criteria. Request every supported finding with file and line,
expectation, severity, confidence and proposed fix, or a clean verdict naming
what was checked. For implementation loops specify the artifact and how
to verify it. The lead reconciles conflicts and verifies the result.
