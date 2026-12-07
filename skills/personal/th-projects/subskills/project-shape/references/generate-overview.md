# Generate Project Overview

Synthesize the pillars into a visual, layman-friendly `about/README.md` — the public face of the project's shape. Makes someone who knows nothing understand what it is, why it exists, how it works, where everything lives.

## Output

A single markdown file at `about/README.md`:
- Embedded SVG/PNG diagrams (prefer Excalidraw; Mermaid/prose fallbacks allowed)
- Prose for a non-technical reader
- Links into pillars for depth

## Prerequisites

- ≥2 pillars exist (heart-and-soul + one other)
- Prefer `/th-engineering` (excalidraw-diagram) + a working renderer
- If Excalidraw unavailable, use Mermaid or skip diagrams that don't materially help

## Process

### Phase 1: Extract the Narrative

Read each pillar, extract the layman-relevant essence. Only what helps someone *understand* the project, not every technical detail.

| Pillar | Extract... | Skip... |
|--------|-----------|---------|
| **heart-and-soul** | Core thesis, what it IS and IS NOT, non-negotiable principles (in plain language), v1 scope | Internal workflow rules, development process |
| **legends-and-lore** | Key architectural decisions and *why* they were made, major trade-offs | Wire formats, field numbers, protobuf schemas |
| **spec-and-spine** | Feature areas and what they do (from requirement names), v1 coverage | WHEN/THEN scenarios, requirement IDs, scope tags |
| **lay-and-land** | Component names and what each one does, how data flows, deployment | Internal dependency details, infrastructure specifics |
| **craft-and-care** | The existence of a deliberate engineering character and quality bar | Internal process minutiae, tool recipes, CI commands |

### Phase 2: Design the Diagrams

Plan 3-5 diagrams that visually argue the project's story. Prefer Excalidraw when available. Each diagram should teach something that prose alone can't convey.

#### Diagram 1: The Vision (required)

**What it argues**: What this project IS — its core thesis in visual form.

Source: `about/heart-and-soul/vision.md`

Approach:
- Use the `/th-engineering` (excalidraw-diagram) skill's conceptual/simple mode
- Show the core transformation or value proposition
- Include what the project IS NOT as a visual contrast (crossed-out or dimmed alternatives)
- This should be the hero image at the top of the document

#### Diagram 2: The Architecture (required)

**What it argues**: How the major pieces fit together.

Source: `about/lay-and-land/components.md`, `about/heart-and-soul/architecture.md`

Approach:
- Use `/th-engineering` (excalidraw-diagram) at the comprehensive level
- Show components as distinct shapes reflecting their roles
- Show data flow with labeled arrows
- Mark boundaries (trust, ownership, deployment)
- A layman should see "these are the parts and here's how they connect"

#### Diagram 3: The Scope (recommended)

**What it argues**: What v1 delivers vs what comes later.

Source: the v1 ships/defers sections of `about/heart-and-soul/vision.md` (or `v1.md` if split out)

Approach:
- Side-by-side or inside/outside visual
- v1 features in solid colors, deferred features dimmed or outlined
- Makes the scope boundary viscerally clear

#### Diagram 4: The Pillar Model (recommended)

**What it argues**: How the project's knowledge is structured.

Source: The five-pillar model itself

Approach:
- Show the semantic spine plus the two cross-cuts
- WHY → HOW → WHAT with representative content from each, with `lay-and-land` as the spatial map and `craft-and-care` as the engineering-character band
- This is meta — it explains how to navigate the docs themselves

#### Diagram 5: Domain-Specific (optional)

**What it argues**: Whatever concept is most unique or hardest to explain about this project.

Source: Varies — the most distinctive RFC, the core protocol, the key innovation

Approach:
- Use comprehensive mode with evidence artifacts
- This is where the project's personality shines

### Phase 3: Generate

For each diagram:

1. **Design** using `/th-engineering` (excalidraw-diagram) methodology (depth assessment → concept mapping → pattern selection → sketch → JSON)
2. **Render** using the best available pipeline for the environment
3. **Prefer SVG** for clean markdown embedding; PNG is acceptable when SVG export is unavailable
4. **Validate** through the render-view-fix loop until the diagram passes quality checks
5. **Store** diagram sources in `about/assets/` (or `about/lay-and-land/assets/`)

### Phase 4: Write the Document

Structure the markdown document with this skeleton:

```markdown
# [Project Name]

> [One-sentence thesis from heart-and-soul/vision.md — the "elevator pitch"]

![Vision diagram](assets/vision.svg)

[2-3 paragraphs expanding the thesis in plain language. What problem does this
solve? For whom? What changes in the world when this project succeeds?]

## What This Is Not

[Explicit non-goals from vision.md, rewritten for a general audience.
This section prevents misunderstanding and scope creep.]

## How It Works

![Architecture diagram](assets/architecture.svg)

[Walk through the architecture diagram in prose. Name each component,
explain what it does in one sentence, explain how data flows between them.
Write as if the reader has never seen a system diagram before.]

## What V1 Delivers

![Scope diagram](assets/scope.svg)

[List what ships and what's deferred, with brief rationale for each deferral.
Frame positively — what users GET, not what's missing.]

## Core Principles

[The non-negotiable rules from doctrine, rewritten in plain language.
Each principle should be one sentence with a brief "which means..." explanation.
A reader should understand WHY each principle exists, not just WHAT it says.]

## Navigating the Documentation

![Pillar model diagram](assets/pillars.svg)

This project's documentation is organized by pillar (list only the pillars that exist):

| Pillar | Location | What You'll Find |
|--------|----------|-----------------|
| **Heart and Soul** | `about/heart-and-soul/` | Vision, principles, scope boundaries |
| **Legends and Lore** | `about/legends-and-lore/` | Technical design decisions and contracts |
| **Spec and Spine** | `openspec/` | Detailed feature requirements |
| **Lay and Land** | `about/lay-and-land/` | System maps and component topology |
| **Craft and Care** | `about/craft-and-care/` | Engineering character, standards, testing, review, observability, and maintenance expectations |

[Brief guidance: "Start with heart-and-soul/vision.md for the full thesis.
Read legends-and-lore/ when you need to understand a technical decision.
Check openspec/ for the exact requirements before implementing.
Consult lay-and-land/ when you need to find where something lives.
Consult craft-and-care/ when you need to know what kind of engineering conduct and quality bar this project expects."]

## [Optional: Domain-Specific Section]

![Domain diagram](assets/domain.svg)

[If Diagram 5 exists, explain the project's most distinctive concept here.]
```

### Phase 5: Review

Use the review protocol from `references/review-protocol.md` but with modified review agents:

#### Overview Coherence Review

```
You are reviewing a project overview document intended for a layman audience.
Evaluate:
1. ACCESSIBILITY — Would a non-technical person understand this?
   Flag jargon, unexplained acronyms, and assumed knowledge.
2. ACCURACY — Does the overview faithfully represent the project?
   Cross-check claims against the source pillar documents.
3. COMPLETENESS — Are the relevant pillars represented, including a light-touch mention of `craft-and-care` as the execution-quality pillar?
   Is anything important missing?
4. NARRATIVE — Does it tell a coherent story?
   Is there a clear thread from "why this exists" to "how to navigate"?
5. DIAGRAMS — Do the diagram descriptions match what the diagrams show?
   Are diagrams referenced at the right point in the narrative?
```

#### Overview Adversarial Review

```
You are a skeptical first-time reader who knows nothing about this project.
After reading the overview:
1. What questions do you still have?
2. What confused you?
3. What claims seem unsubstantiated?
4. Where did the writing assume you already knew something?
5. Is there anything that sounds like marketing rather than substance?
```

## Writing Guidelines

- **No jargon without explanation** — define technical terms inline
- **Concrete over abstract** — "processes 10,000 events per second", not "high throughput"
- **Active voice** — "The runtime composites the scene", not "The scene is composited by the runtime"
- **Short paragraphs** — 2-4 sentences max; keep it scannable
- **Diagrams do the heavy lifting** — prose explains the diagram, not vice versa
- **Link, don't duplicate** — point into pillars for depth
- **"Explain it to a friend" test** — read each section aloud; if it sounds like documentation, rewrite

## Anti-Patterns

- **Internal README** — writing for the team, not for someone who just found the project. The overview is external-facing.
- **Feature list** — what it does without why or how. Features belong in specs.
- **Diagram dump** — diagrams without walk-through prose. Every diagram needs a narrative companion.
- **Copy-paste from doctrine** — doctrine is for implementors; rewrite for laypeople.
- **Stale overview** — update when pillars change. Include in the maintenance protocol.
