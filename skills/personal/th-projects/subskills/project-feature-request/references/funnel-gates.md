# Funnel Gates: Inputs, Exit Criteria, Kill Conditions

Each gate has a required output. A gate may be *brief* (small requests answer
most gates in a sentence) but never *skipped* — a skipped gate is where scope
creep and doctrine drift enter.

## Gate 0 — Baseline

**Input**: repository; `about/` and `openspec/` if present.
**Do**: run `bash <th-projects>/subskills/project-shape/scripts/shape-scan.sh "$(git rev-parse --show-toplevel)"`
when available (resolve `<th-projects>` from the loaded skill path so git
telemetry activates); else glance for the pillars manually.
**Output**: one line per pillar — present/absent (absent is not a defect),
and whether it constrains this request.
**Exit**: you know which later gates have a normative source, which are
[Inferred].
**Never**: block the funnel on missing shape. Note it, suggest project-shape
separately, continue in lite mode.
**When `EXECUTABLE_SHAPE=OVERGROWN`** (including `stale-changes`): warn with
the tripped `SHAPE_SIZE_FLAGS`, recommend running
[`../../compact/SKILL.md`](../../compact/SKILL.md) first, and enforce
**One-In / Cost-Declared** — if the request introduces a new surface,
daemon/worker, guard/check, or dark feature flag, Gates 1/4/5 must either
(a) name what existing surface, spec, or guard it deletes or replaces in the
same delivery, or (b) record an explicit 30-day cutover/removal TTL in the
changeset `proposal.md` (unless the human owner explicitly waives it).

## Gate 1 — Concretize the Motif

**Input**: the raw request, the requester.
**Do**: grill one question at a time (see SKILL.md "Interview Discipline" —
carry a recommended answer, explore the codebase before asking the human)
until you can state, in the requester's own language:
- **Problem** — what hurts today, with a concrete example
- **Who** — which user/persona hits it, how often
- **Success** — what observable behavior changes when this ships
- **Motif** — the recurring need this instances (a request is one instance;
  the spec names the pattern so the design generalizes the right amount and no
  further)

Challenge patterns (borrow from
`../../project-shape/references/consultative-bootstrapping.md`):
- "Give me the last time this actually happened."
- "If we shipped only half of this, which half is the point?"
- "What are you doing today instead, and why is that intolerable?"
- "Is this the need, or the solution you already picked for it?"

**Exit**: problem + success criteria are falsifiable; the motif is named.
**Kill**: requester cannot produce a concrete instance — park it as an
observation, not a feature.

## Gate 2 — Doctrine

**Input**: Gate 1 output; `about/heart-and-soul/` if present.
**Do**: check the request against vision, non-negotiables, and explicit scope
boundaries ("what this is NOT").
**Output**: one of —
- **Aligned**: cite the specific principle or scope line it serves
- **Conflict**: cite the contradicted principle; outcome is *reject* or
  *escalate a doctrine change* (full alignment required), never a quiet
  exception
- **No doctrine**: record your alignment judgment as [Inferred]; flag that the
  project is accumulating direction debt

**Exit**: an explicit verdict with citation.
**Kill**: conflict + requester unwilling to escalate doctrine. Record the
rejection; this is the funnel working, not failing.

## Gate 3 — Topology

**Input**: Gates 1-2 output; `about/lay-and-land/` if present.
**Do**: name the components touched, boundaries crossed, integration points
added, and where the new behavior is observable.
**Output**: a placement statement — "lives in X, talks to Y over Z, changes
the A↔B contract / changes no contracts".
**Exit**: someone who knows the codebase could point at the directories.
**Kill / loop**: honest answer is "everywhere" → it's a program not a feature.
Return to Gate 1 and split by motif.

## Gate 4 — Design Sketch

**Input**: Gates 1-3; `about/legends-and-lore/` conventions
(`../../project-shape/references/pillar-legends-and-lore.md`).
**Do** (medium+): draft the minimal design delta — the state machine, wire
contract, or data shape genuinely new, plus trade-offs considered and rejected;
an RFC only when the decision is hard to reverse or crosses components.
Reuse existing contracts by reference.
For a human-facing surface, load `/th-design` and only its relevant subskill;
capture experience expectations (including discoverability, accessibility,
loading/latency, errors, and interruption where applicable) as observable
contract inputs. Backend-only work skips this callout.
**Do** (small): one sentence — why no design delta is needed.
**Exit**: a reviewer could disagree with something specific.
**Kill / park**: no technically credible path — write the exploratory RFC stub
stating what would have to become true, and park.

## Gate 5 — Specification

**Input**: all prior gates; `../../../references/spec-format.md`; existing
`openspec/` tree.
**Do**:
- This is *proposed future behavior*, so it takes the delta path
  (spec-format.md routing rule): scaffold a changeset with
  `openspec new change "<slug>"` and write delta specs
  (`## ADDED/MODIFIED/REMOVED Requirements`) under it. CLI unavailable → write the
  full delta spec text into the funnel summary for `project-direction` to
  integrate; never hand-write `openspec/changes/` structure.
- Check active `openspec/changes/*/specs/` first — active changes override
  main specs; extend an active change covering the same capability rather
  than forking a parallel one
- Target an existing spec (`MODIFIED`, or `ADDED` requirements within its
  scope) when the capability fits; name a new `{category}-{name}` spec only
  for genuinely new capabilities
- Give every requirement `ID`/`Source`/`Scope` lines per spec-format.md —
  `Source:` cites the Gate 2 doctrine principle or Gate 4 design sketch
- Write WHEN/THEN scenarios for success, error, and edge behavior (observable
  behavior only — no internal architecture)
- Run `spec-format.md`'s Semantic Quality Gate. Cover each applicable risk
  dimension or record why it is N/A; every Gate 1 success criterion maps to a
  scenario, and no unresolved `TODO`/`TBD` survives in mandatory behavior
- Put **out of scope** and non-goals in the changeset proposal; reference them
  from the funnel summary rather than adding unsupported headings to delta specs
- Validate mechanically before presenting:
  `uv run <th-projects>/scripts/spec-trace-check.py <repo-root> --authoring`

**Exit**: every Gate 1 success criterion maps to ≥1 scenario; every scenario is
testable as written.
**Kill / loop**: a requirement resists WHEN/THEN phrasing — still a feeling,
not a behavior. Return to Gate 1 for that slice.

## Gate 6 — Engineering Bar

**Input**: Gate 5 spec delta; `about/craft-and-care/` if present.
**Do**: import applicable standards into acceptance criteria —
- Testing: what proves each scenario (unit/integration/manual), regression
  expectations
- Observability: what gets logged/measured so behavior is verifiable in
  production
- Review and compatibility expectations for the touched boundaries
- Migration/rollback notes when behavior changes under users

Craft-and-care absent → state the bar you assume, labeled [Inferred], so
sign-off includes the quality contract, not just the feature.

Place testing, observability, migration, rollback, and review work in changeset
tasks/acceptance criteria unless users can observe the behavior directly. If
the project bar is absent or silent, load `/th-engineering` and only its one
relevant subskill.

**Exit**: "done" is defined across the changeset, including its observable spec
delta and tasks/acceptance contract; an implementer needs no follow-up question
to know what quality means here.

## Funnel Summary Template

```
## Feature Request: {name}
Size: {small|medium|large}
Baseline: {doctrine/spec commit SHA}
- G0 Cost / Offset: {n/a | OVERGROWN — deletes/replaces <X> | 30-day TTL: <YYYY-MM-DD> | owner-waived}
- G1 Motif: {problem → motif} [evidence]
- G2 Doctrine: {aligned|conflict|inferred} — {citation}
- G3 Topology: {placement statement}
- G4 Design: {sketch ref | "not needed because…"}
- G5 Spec: {spec path(s), N scenarios, out-of-scope list}
- G6 Bar: {standards imported | assumed bar}
Open questions: {…}
Sign-off: {human identity, date, approved artifact}
Recommended handoff: {project-direction | beads-writer | park | reject}
```
