---
name: project-shape
description: >
  Use when analyzing or bootstrapping the five-pillar knowledge architecture of a software project:
  about/heart-and-soul (doctrine), about/legends-and-lore (RFCs/design contracts), about/lay-and-land
  (topology), about/craft-and-care (execution-quality standards), and openspec/ (capability specs
  at root). Use when: starting a new project's knowledge structure, auditing documentation health,
  onboarding, deciding where knowledge belongs, or mapping system topology. Triggers:
  "project shape", "bootstrap docs", "where should this go", "what's this project about",
  "project pillars", "heart and soul", "spec structure", "knowledge architecture", "system
  map", "topology", "lay of the land", "set up project structure".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - Claude Fable 5.1
    - Claude Fable 5.2
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-08"
---

# Project Shape

A project's **shape** = the knowledge architecture making it comprehensible to humans and LLMs. Not code — structured understanding of *what* a project is, *why* it exists, *how* it works, *where* it lives, *what* must be built, *who* you must be when you change it.

**Visualization**: prefer `/th-engineering` (excalidraw-diagram) + SVG render when supported and the diagram materially aids comprehension. Else fall back to Mermaid or prose. Never block shape work on diagram tooling.

## Sample triggers

- "Help me set up the docs structure for this project"
- "What's this project about / where should this idea be documented?"
- "Audit our documentation health — is the shape executable, and what can go?"
- "Map this system's topology"

**Not for:** one concrete feature request (`../project-feature-request/` runs
the funnel); prioritization or "what next" (`../project-direction/`); scored
repo health audits (`../project-review/`); README/docs *craft* quality on a
single doc (`/th-engineering` documentation — this subskill owns where
knowledge lives, not how well one file reads).

## The Five-Pillar Model

Five knowledge layers, each answering a different question. They are a vocabulary for where knowledge belongs, not a checklist: a project holds only the pillars it needs.

| Pillar | Folder | Navigator (`doctrine` subskill) | Question | Content |
|--------|--------|-------------|----------|---------|
| **Doctrine** | `about/heart-and-soul/` | `heart-and-soul` | **WHY** does this exist? | Vision, principles, non-negotiables, scope boundaries, what it is NOT |
| **Design Contracts** | `about/legends-and-lore/` | `legends-and-lore` | **HOW** will it work? | RFCs for hard-to-reverse or cross-component decisions: wire contracts, state machines, trade-offs |
| **Capability Specs** | `openspec/` | `spec-and-spine` | **WHAT** exactly must be built? | Normative requirements, WHEN/THEN scenarios, testable acceptance criteria |
| **Topology** | `about/lay-and-land/` | `lay-and-land` | **WHERE** does everything live and connect? | Component diagrams, dependency boundaries, data flow, deployment topology, integration maps |
| **Engineering Standards** | `about/craft-and-care/` | `craft-and-care` | **WHO ARE WE WHEN WE BUILD?** | Implementation quality bar, testing discipline, review expectations, observability, dependency hygiene, documentation, maintainability |

Four pillars live under `about/` (project self-knowledge, poetic names). `openspec/` stays at root — a product with its own structure/conventions.

**Optional `.syzygy` canon.** A governance-plane repo may instead keep its shape under `.syzygy/`: doctrine at `.syzygy/governance/doctrine/`, design contracts at `.syzygy/governance/contracts/`, engineering standards/policies at `.syzygy/governance/policies/`, topology at `.syzygy/map/`; `openspec/` is unchanged. `shape-scan.sh` detects either canon (labeling `[SYZYGY-CANON]`), warns `[DUAL-CANON]` if a pillar exists in both, and `shape-init.sh` refuses to scaffold an `about/` mirror of a pillar already living under `.syzygy/`. Only the doctrine path is fixed by that canon's own doctrine; the other three are detection candidates a project's schema RFCs may refine.

**Start small; add a pillar on a trigger.** A new project's shape is a one-page vision (`about/heart-and-soul/vision.md`: thesis, non-goals, numbered rules, what v1 ships and defers) plus specs whose requirements are cited by tests. Design contracts, topology and engineering standards are each added only when a named failure calls for one, and the pillar's `README.md` records that failure on a `Trigger:` line:

| Failure observed | Add |
|---|---|
| A decision is hard to reverse or crosses components | One RFC for that decision (`legends-and-lore`) |
| Agents or contributors keep misplacing components | `lay-and-land` |
| Review keeps re-arguing the same quality question | `craft-and-care`, recording only deviations from `/th-engineering`'s engineering bar |

The test for any shape document: **does it let a check, a test or a decision happen that otherwise could not?** If not, it should not exist.

**Traceability is links, not a document per layer.** The link checked mechanically is spec requirement → test (`<th-projects>/scripts/spec-trace-check.py`, run by the project). A requirement's `Source:` may cite doctrine directly; an RFC sits between them only when that decision needed one. Topology and `craft-and-care` cross-cut: where work lands, and how it must be carried out.

**Pillar docs are present-tense state, not history.** Every pillar file states what the project is and intends *now*. A changed decision is rewritten in place and a superseding rule deletes the rule it replaces. No live file carries a decision record: how intent changed lives in git history, and where the owner wants it readable, in a dedicated archive folder (`about/archive/` by default) that agents do not read unless asked and the scan does not count. A ledger of open items (a parked idea, a pending owner decision) is state, and holds only entries still open.

## Quick Start: Assess Shape

Run the scanner for a health report (which pillars exist, maturity, gaps):

```bash
bash <skill-path>/scripts/shape-scan.sh [project-root]
```

The scan ends with `EXECUTABLE_SHAPE` (`NONE`/`UNPROVEN`/`EXECUTABLE`/`OVERGROWN`) and the counts behind it, beside the presence-based `SHAPE_LEVEL`. For thresholds, size budgets and the transition between the two, read [`references/maturity-rubric.md`](references/maturity-rubric.md) — load when interpreting a scan or asked what counts as mature.

If scanning is unavailable, check manually for each pillar:

1. **Doctrine?** — `about/heart-and-soul/`, `heart-and-soul/`, `vision.md`, `MANIFESTO.md`, `PHILOSOPHY.md`, or doctrine-like `README.md`
2. **Design contracts?** — `about/legends-and-lore/`, `docs/rfcs/`, `docs/adrs/`, numbered design docs
3. **Specs?** — `openspec/`, `specs/`, `requirements/`, WHEN/THEN files, formal requirement IDs
4. **Topology?** — `about/lay-and-land/`, `maps/`, `architecture/`, component diagrams, deployment docs, `ARCHITECTURE.md`
5. **Engineering standards?** — `about/craft-and-care/`, `engineering-bar.md`, `testing-and-verification.md`, review/verification/observability standards, or quality doctrine scattered in contributor docs

Rate each: **absent** (fine when nothing has triggered it) → **nascent** (scattered) → **structured** (dedicated home, authored) → **mature** (executable: its requirements are cited by tests, its rules are held by checks, and it is no larger than the project needs).

## Workflow 1: Bootstrap Shape (new project)

Bootstrapping is **consultative**, not template-filling, and it produces the minimal shape: a one-page vision and the first specs. Extract them from the human's head via structured dialogue, synthesis, adversarial review.

**Quality gates:**
- Most capable model available, at `high` reasoning effort where the
  harness exposes the setting (chosen at session or dispatch start, not
  mid-run).
- Keep one bootstrap owner, drafting in its own warm
  session. The interview is the evidence, and a cold pillar worker would have
  to be re-briefed from it at full price. Hand a pillar cluster to a subagent
  only when its investigation (large-repo topology, RFC code archaeology)
  would flood the owner's context with material later pillars don't need.
  Review is different: it stays independent and fresh-context.
- Never self-review — independent review subagents when the environment supports them.
- Challenge the user — accept vague answers only to push deeper, never to ship.

**Fallback modes** (degrade presentation, not rigor):
- Full — highest model, independent review subagents, diagrams via `/th-engineering`.
- Lite — single agent + deliberate self-critique + user review when subagents unavailable.
- No-diagram — Mermaid or prose when diagram tooling unavailable.

**Process:**

1. **Interview** — Socratic extraction of identity, boundaries and principles; the architecture, standards and contracts tracks run only when their pillar has a trigger. Read [`references/consultative-bootstrapping.md`](references/consultative-bootstrapping.md) for question banks + challenge patterns.
2. **Synthesize** — distill answers into drafts. Use the human's own language.
   Make trade-offs explicit. Flag contradictions. Draft pillar by pillar in
   the owner's session; split to a pillar/doc-cluster worker only under the
   flooding exception above.
3. **Independent review** — a fresh context reviews the draft with coherence +
   adversarial lenses, and stops at the first clean round or the cap. Read
   [`references/review-protocol.md`](references/review-protocol.md).
4. **Revise + present** — incorporate findings, present for validation. If "not quite right" → return to interview, don't patch.
5. **Scaffold + install** — run `shape-init.sh` (vision + `openspec/` by default), populate with the reviewed docs, and vet the generated `doctrine` package with `/th-engineering` (skill-standards) before relying on it.

**Order:** vision first, then specs **alongside behavior**: a requirement lands with, or shortly before, the code and test that exercise it, never weeks ahead of code that is on hold. Further pillars follow their triggers, in any order.

Read [`references/bootstrapping.md`](references/bootstrapping.md) for the step-by-step guide, pillar triggers, and the local-skill review loop.

## Workflow 2: Translate Ideas into Requirements

The shape model funnels ideas into code. Idea → doctrine gate → topology placement → design sketch → WHEN/THEN spec scenarios → tasks. Ideas enter fuzzy, exit precise; bad ideas die early on doctrine misalignment. A gate whose pillar the project does not have is skipped, not backfilled.

To run this funnel end-to-end for one concrete feature request, use [`../project-feature-request/SKILL.md`](../project-feature-request/SKILL.md). This section is the model it implements.

**When ideas don't fit:**
- Contradicts doctrine → reject, or evolve doctrine via
  [`references/doctrine-amendment.md`](references/doctrine-amendment.md) —
  drafted by agents, adopted only by the human owner, downstream sweep in the
  same session.
- No technical path → park it; `../project-feature-request/` records where.
- Sound but not specifiable → too vague; break down further.

## Workflow 3: Audit and Maintain Shape Health

For an existing project, check that the shape is executable, current, and no larger than the project needs.

**Assessment dimensions:**
1. **Executability** — requirements cited by tests? Rules held by checks? (`EXECUTABLE_SHAPE` and its counts.)
2. **Freshness** — specs current with code? Any spec far ahead of code that is on hold?
3. **Gaps** — shipped behavior with no spec? A recurring failure that a missing pillar would stop?
4. **Dead weight** — documents no check, test or decision depends on; pillars with no recorded trigger; size flags from the scan.
5. **Execution drift** — standards out of sync with how the project is actually changed?
6. **Tense** — stateful pillar docs carrying decision history (dated updates, "decided X, now Y", superseded wording kept inline)? Rewrite to present-tense intent; move the history to the archive folder if it is worth keeping.

**Maintenance protocol** when code diverges from docs:
1. **Detect** — compare implementation against spec requirements, RFC contracts, doctrine.
2. **Update** — rewrite the affected sections in place; a superseding rule deletes the one it replaces.
3. **Review the delta** — independent review of changed sections only, with the stop rule in [`references/review-protocol.md`](references/review-protocol.md).
4. **Present** — show diff + review summary before committing.

**Curation round** (subtraction): run [`../compact/SKILL.md`](../compact/SKILL.md) at each milestone close, and whenever the scan reports `OVERGROWN`. It measures, deletes what fails the shape test, and reports before/after counts; doctrine deletions still go through [`references/doctrine-amendment.md`](references/doctrine-amendment.md).

**Related:** [`../project-direction/SKILL.md`](../project-direction/SKILL.md) for full direction analysis with priority-weighted plans; [`../spec-concretization/SKILL.md`](../spec-concretization/SKILL.md) for exhaustive spec↔code reconciliation; [`../project-feature-request/SKILL.md`](../project-feature-request/SKILL.md) for a single idea through the funnel.

## Workflow 4: Generate Project Overview

Synthesize pillars into a visual, layman-friendly `about/README.md` with embedded Excalidraw SVG diagrams — the public face of the project's shape.

**Requirements:** a vision plus one other pillar; write it only when someone outside the project will read it; use
`/th-design` (information-design or accessibility) for the overview's human
reading experience when needed, and `/th-engineering` (excalidraw-diagram) only
when a diagram materially aids comprehension. Fall back to Mermaid/prose;
independent review when available, else explicit accessibility/adversarial
self-check + user validation.

**Process:** extract layman-relevant essence per pillar → design 3-5 diagrams arguing the project's story → generate via excalidraw-diagram + render SVG (render-view-fix loop) → write structured markdown (thesis → what it's not → how it works → v1 delivers → principles → navigating docs) → review (accessibility + adversarial subagents) → commit to `about/README.md`, sources in `about/assets/`.

Read [`references/generate-overview.md`](references/generate-overview.md) for diagram specs, document skeleton, review-agent prompts, and writing guidelines.

## Reference Index

### Diagrams

Rendered visuals for the shape model (each `.svg` has an editable `.excalidraw` source). Regeneration specs live in [`references/diagram-specs.md`](references/diagram-specs.md) — load only when regenerating with /th-engineering's excalidraw-diagram:

| Diagram | Shows |
|---------|-------|
| [`assets/five-pillars-health-risks.svg`](assets/five-pillars-health-risks.svg) ([source](assets/five-pillars-health-risks.excalidraw)) | The failure each pillar prevents: add a pillar when its failure shows up |
| [`assets/idea-funnel.svg`](assets/idea-funnel.svg) ([source](assets/idea-funnel.excalidraw)) | Idea-to-spec funnel and the gate each pillar answers |
| [`assets/review-fanout.svg`](assets/review-fanout.svg) ([source](assets/review-fanout.excalidraw)) | Audit fan-out across pillars in Workflow 3 |
| [`assets/coordinator-workflow.svg`](assets/coordinator-workflow.svg) ([source](assets/coordinator-workflow.excalidraw)) | End-to-end coordinator workflow across shape phases |

### Pillar Guides

| Pillar | Reference | Read when... |
|--------|-----------|-------------|
| Doctrine | [`references/pillar-heart-and-soul.md`](references/pillar-heart-and-soul.md) | Bootstrapping vision, writing non-negotiables, scoping v1 |
| Design Contracts | [`references/pillar-legends-and-lore.md`](references/pillar-legends-and-lore.md) | Structuring RFCs, running reviews, capturing trade-offs |
| Capability Specs | [`references/pillar-spec-and-spine.md`](references/pillar-spec-and-spine.md) | Writing requirements, WHEN/THEN scenarios, spec lifecycle |
| Topology | [`references/pillar-lay-and-land.md`](references/pillar-lay-and-land.md) | Mapping components, boundaries, data flow, deployment |
| Engineering Standards | [`references/pillar-craft-and-care.md`](references/pillar-craft-and-care.md) | Defining the implementation quality bar, review standards, verification, observability, maintainability |

### Process Guides

| Guide | Reference | Read when... |
|-------|-----------|-------------|
| Doctrine Amendment | [`references/doctrine-amendment.md`](references/doctrine-amendment.md) | Changing or deleting doctrine — proposal delta, capped review, owner adoption, downstream sweep |
| Consultative Bootstrapping | [`references/consultative-bootstrapping.md`](references/consultative-bootstrapping.md) | Extracting shape from a human for a new project — interview tracks, challenge patterns, synthesis rules |
| Review Protocol | [`references/review-protocol.md`](references/review-protocol.md) | Reviewing shape docs with independent subagents — agent specs, the clean-round stop rule, anti-patterns |
| Bootstrapping | [`references/bootstrapping.md`](references/bootstrapping.md) | Establishing the minimal shape from scratch, and adding a pillar on its trigger |
| Local Skill Templates | [`references/local-skill-templates.md`](references/local-skill-templates.md) | Installing the `doctrine` superskill: router template, per-pillar subskill templates, migration from five top-level skills |
| Generate Project Overview | [`references/generate-overview.md`](references/generate-overview.md) | Creating a layman-friendly about/README.md with Excalidraw diagrams |
| Maturity Rubric | [`references/maturity-rubric.md`](references/maturity-rubric.md) | Understanding `EXECUTABLE_SHAPE`, size budgets, `SHAPE_LEVEL`, and the transition between them |
| Evaluation Scenarios | [`references/evaluation-scenarios.md`](references/evaluation-scenarios.md) | Testing the skill package itself across strong/weak environments and legacy/scaffolded repos |

### Scripts

| Script | Run when... |
|--------|-------------|
| [`scripts/shape-scan.sh`](scripts/shape-scan.sh) `[project-root]` | Assessing an existing project's shape — reports which pillars exist, their maturity, and gaps |
| [`scripts/shape-init.sh`](scripts/shape-init.sh) `[project-root] [--pillars=1,3\|all] [--skills-only] [--tools=...]` | Scaffolding the minimal shape (or named pillars) and generating correctly-formatted local skills |
| [`scripts/validate_local_skill.py`](scripts/validate_local_skill.py) | Internal fail-closed YAML/frontmatter validator used by `shape-scan.sh`; run through `uv` |
| [`scripts/self-test.sh`](scripts/self-test.sh) | Verifying the scanner/scaffolder against fixtures after changing `SKILL.md`, `shape-scan.sh`, or `shape-init.sh` |
| [`scripts/eval-fallbacks.sh`](scripts/eval-fallbacks.sh) | Confirming constrained-environment fallback behavior is still documented after changing fallback guidance |

## Local Skill Installation

Each pillar the project has gets a local navigation skill — an **index with selection guidance**, not a copy of pillar content. It says *which file to read* for a task, not *what the file says*. They ship as subskills of **one `doctrine` superskill**, so the project spends a single entry in the agent's global catalog:

```text
.claude/skills/doctrine/SKILL.md                    # router (the catalog entry)
.claude/skills/doctrine/subskills/<pillar>/SKILL.md # one per pillar present
```

Preferred path generates the whole package, correctly formatted:

```bash
bash <skill-path>/scripts/shape-init.sh [project-root] --skills-only --pillars=1,3 --tools=claude,codex
```

For the manual path — router and per-pillar templates, the mandatory `name`/`description`-only frontmatter (scanner rejects extra keys), required progressive-discovery structure, and the migration procedure for projects still on top-level pillar skills — read [`references/local-skill-templates.md`](references/local-skill-templates.md). Superskill package rules live in `/th-engineering` (skill-standards, `references/superskills.md`). After writing, validate with `scripts/shape-scan.sh` (reports `DOCTRINE_LAYOUT=SUPERSKILL|LEGACY|MIXED|NONE` and flags a router that fails to link an installed subskill) + `scripts/self-test.sh` + `scripts/eval-fallbacks.sh`, and fix every reported issue before committing.

## Maintenance Expectations

- Keep metadata, scripts, and references consistent: the same pillar names, triggers and budgets everywhere.
- Treat `shape-scan.sh` as an auditor, not a brochure — prefer conservative assessments.
- Re-run `scripts/self-test.sh` after changing `SKILL.md`, `shape-scan.sh`, or `shape-init.sh`.
- Re-run `scripts/eval-fallbacks.sh` after changing fallback-mode guidance or references.
- Keep `tests/fixtures/` aligned with real scanner behavior — they are package contract, not throwaway data.

## Anti-Patterns

- **README-as-doctrine** — README describes the project to users; doctrine defines what it *believes*. Don't conflate.
- **Shape that only grows** — every audit adds a document and none deletes one. Run `../compact/`.
- **Pillar without a trigger** — scaffolding all five because the model has five. An absent pillar is a correct state.
- **Specs far ahead of code** — requirements written weeks before the behavior, for work that is on hold. Write them alongside.
- **RFC by default** — a design document for a decision that is cheap to reverse and stays inside one component.
- **History in live files** — decision records, dated updates and resolved review rounds beside present-tense text. They belong in git or the archive folder.
- **Doctrine without specs** — principles that never become testable requirements. Specs make doctrine actionable.
- **Pillar without skill** — knowledge exists but agents can't find it. Install the `doctrine` superskill.
- **Top-level pillar skills** — one capability charged several always-loaded catalog descriptions. Consolidate under the `doctrine` router (`DOCTRINE_LAYOUT=LEGACY` in the scan).
- **Self-reviewed docs** — the LLM that wrote the doc reviews it in the same context. Use independent subagents.
- **Template-filling** — handing templates to the user instead of extracting shape through dialogue. Produces bureaucracy, not doctrine.
