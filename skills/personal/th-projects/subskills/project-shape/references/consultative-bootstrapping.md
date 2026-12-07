# Consultative Bootstrapping Protocol

Extract project shape from a human's head through structured dialogue. Not template-filling — Socratic extraction followed by adversarial refinement.

## Core Principle

The human knows what they want to build but often can't articulate it precisely. Your job:
1. Ask questions that surface implicit assumptions
2. Challenge vague or contradictory answers
3. Synthesize what they *mean*, not just what they *said*
4. Write docs they recognize as their own thinking, made sharper

## Model and Effort Configuration

Shape docs are constitutional — errors cascade into every downstream decision. Spend capability here, not speed.

- **Most capable model available**, at `high` reasoning effort for interview synthesis and drafting, where the harness exposes the setting (chosen at session or dispatch start; a mid-run change discards the warm cache)
- **Raise effort, not prompt pressure** — go above `high` only by dispatching a synthesis step that is still contested after review. Current models take effort as a setting and think adaptively; thinking-budget knobs are gone and "think harder" prose adds nothing
- **Never rush generation** — a flawed vision.md costs more than a delayed one
- **Depth over speed** — one excellent document beats three mediocre ones

### Mid-Tier Model Guidance

If only a mid-tier model is available:

- Narrow each turn — one interview track or doc section at a time
- Make contradictions explicit in the prompt; don't expect the model to infer them
- Shorter synthesis/review loops with more user validation checkpoints
- Conservative wording over polished but speculative prose

The package still applies. Trade-off is throughput and polish, not correctness.

## Phase 1: Discovery Interview

### The Opening Question

Don't start with "what are you building?" — that gets feature lists. Start with:

> **"What problem exists in the world that shouldn't?"**

or

> **"If this project succeeds perfectly, what changes for the people who use it?"**

These surface motivation and values, not features.

### Core Interview Tracks

Run Tracks 1-3 for every project, each 3-5 exchanges deep. Run Track 4, 5 or 6 only when the failure that triggers its pillar has been named (see `bootstrapping.md`); otherwise skip it and write nothing for it.

#### Track 1: Identity (feeds → vision.md)

| Question | Purpose |
|----------|---------|
| "What problem exists that shouldn't?" | Surface core motivation |
| "Who feels this problem most acutely?" | Identify primary user |
| "What do they do today instead?" | Understand the status quo |
| "What would they say if they saw this working?" | Define success in human terms |
| "What is this NOT?" | Prevent scope creep — often more revealing than "what is this" |

**Challenge patterns:**
- If the answer is vague ("make X better"), push: "Better how? For whom? What specifically isn't working?"
- If the answer is a feature ("it'll have a dashboard"), redirect: "What does the dashboard help someone *do* that they can't do now?"
- If the answer is a technology ("we'll use Rust"), redirect: "What property of the system requires that choice?"

#### Track 2: Boundaries (feeds → vision.md ships/defers)

| Question | Purpose |
|----------|---------|
| "If you could only ship three things, what are they?" | Force prioritization |
| "What would you love to build but shouldn't build first?" | Identify deferrals |
| "What's the smallest thing that would be genuinely useful?" | Find the MVP boundary |
| "What would make you embarrassed to ship?" | Find the minimum credible bar for v1 |
| "Who will use v1? How is that different from the eventual audience?" | Scope the user base |

**Challenge patterns:**
- If everything is "v1": "You said X, Y, Z, W are all v1. If you had to cut one, which goes? Why?"
- If nothing is deferred: "What's the hardest thing on this list? What if that took 3x longer than expected — what would you cut?"
- If the minimum bar is vague: "What evidence would make you trust this release? What kind of failure would make you say this was not ready?"

#### Track 3: Principles (feeds → vision.md non-negotiables)

| Question | Purpose |
|----------|---------|
| "What's a design decision you'd refuse to compromise on, even under pressure?" | Surface non-negotiables |
| "What's a mistake you've seen other projects make that you want to avoid?" | Surface anti-patterns |
| "If a new contributor made a PR that worked but violated X, would you reject it?" | Test if a principle is actually non-negotiable |
| "Rank these in order: speed, correctness, simplicity, extensibility" | Force trade-off articulation |

**Challenge patterns:**
- If they say "all of them are non-negotiable": "If two conflict — say performance vs simplicity — which wins?"
- If a principle sounds like a platitude ("clean code"): "Give me a concrete example of what 'clean code' means here. What would you reject?"

#### Track 4: Architecture (on trigger; feeds → about/lay-and-land/)

| Question | Purpose |
|----------|---------|
| "Draw me the system on a whiteboard — what are the boxes and arrows?" | Surface mental model |
| "Where does data enter? Where does it leave?" | Map data flow |
| "What breaks if this component goes down?" | Find critical paths |
| "What's the trust boundary? What can't talk to what?" | Map security boundaries |

#### Track 5: Engineering Character In Practice (on trigger; feeds → about/craft-and-care/)

This track should produce stack-neutral engineering standards and expected engineering posture, not tool choices.

| Question | Purpose |
|----------|---------|
| "When a same-repo refactor is complete, do you prefer deleting the old path or leaving wrappers behind?" | Surface cleanup-vs-compatibility bias |
| "If a solution is more clever but harder to read, when is that acceptable here?" | Surface simplicity-vs-cleverness bias |
| "How much hidden framework magic or implicit behavior are you comfortable with here?" | Surface explicitness-vs-magic bias |
| "What evidence would make you confident this change is safe to merge?" | Surface verification standards |
| "For what kinds of changes do you expect a deliberate second or third verification pass?" | Surface quality-over-throughput bias |
| "When a bug is fixed here, what kind of regression protection do you expect?" | Extract testing discipline |
| "What operational signals would tell you this change is healthy in production?" | Extract observability and operational care expectations |
| "What kinds of code review feedback should block a merge here?" | Surface review quality bar |
| "When review feedback comes in, how should engineers distinguish valid criticism from low-rigor or incorrect claims?" | Surface humility-with-pushback review posture |
| "When something goes wrong, should the system fail clearly or try to fall back quietly?" | Surface fail-fast-vs-fallback bias |
| "If behavior or assumptions change, do you want the relevant docs and contracts updated in the same change?" | Surface same-change-doc-update bias |
| "If a quick patch would suppress the symptom but a deeper fix would take longer, which do you want?" | Surface durable-fix bias |
| "What sort of change would technically work but still be unacceptable?" | Expose maintainability, clarity, or hygiene boundaries |

**Challenge patterns:**
- If the answers name tools instead of principles: "What outcome do you need from that tool? State the standard without the vendor."
- If the answers are generic: "What would a concrete violation look like in a PR?"
- If everything is "use best practices": "Which two or three rules would you actually reject work over?"
- If they want compatibility layers by default: "Is there a real external consumer, or is this just internal inertia?"
- If they accept vague logging: "When an exception happens at 3am, what should the logs tell you about likely causes?"
- If they accept hidden magic: "What debugging cost are you willing to pay for that convenience?"
- If they want quiet fallbacks: "Is graceful degradation actually required, or are we hiding a defect?"
- If they optimize for speed over verification: "What class of bug would make that trade-off look irresponsible in hindsight?"
- If they say 'always accept feedback': "Should engineers agree performatively, or should they push back when a claim is technically wrong?"

#### Track 6: Design Contracts (on trigger; feeds → about/legends-and-lore/)

Only pursue this track for a decision that is hard to reverse or crosses components:

| Question | Purpose |
|----------|---------|
| "What technical decisions have you already made that are hard to reverse?" | Identify load-bearing contracts |
| "What protocols/formats/APIs does this system expose or consume?" | Map integration contracts |
| "What performance budgets matter?" | Extract quantitative constraints |

## Phase 2: Synthesis

After the interview, synthesize — don't transcribe. The human said many things; find the coherent thread.

### Subagent Dispatch Guidance

Synthesize pillar by pillar in the lead's own session, in pillar order. The lead holds the interview; a fresh pillar worker would re-read it cold and lose the human's phrasing. Keep drafts from blurring by finishing and checkpointing each pillar to disk before starting the next, not by splitting sessions. Autocompaction then works from the written drafts instead of from half-remembered dialogue.

Dispatch a pillar subagent only when that pillar needs investigation that would flood the lead's context (e.g. mapping topology across a large codebase, or RFC archaeology). The lead still owns the interview, routes evidence to that worker, and reconciles cross-pillar contradictions. Independent review is the exception that stays fresh-context by design (`review-protocol.md`).

### Synthesis Steps

1. **Extract the thesis** — One paragraph that captures what this project IS, distilled from Track 1 answers
2. **Extract the anti-thesis** — What this project IS NOT, from Track 1 "what is this not" + Track 2 deferrals
3. **Extract principles** — a few non-negotiable rules from Track 3, stated as constraints ("X must never Y"); note which a check could enforce
4. **Extract the scope** — V1 ships/defers from Track 2
5. **Extract the topology or engineering bar** — only if Track 4 or 5 ran

### Synthesis Rules

- **Use the human's language** — If they said "the screen is sovereign," keep that phrase. Don't normalize it to corporate-speak.
- **Make implicit trade-offs explicit** — If they ranked speed > correctness, state it: "When speed and correctness conflict, speed wins."
- **Test each principle** — For every non-negotiable, ask: "Can I construct a scenario where this would be violated? Would the user actually reject that?"
- **Flag contradictions** — If Track 1 says "simple" but Track 4 reveals six interconnected services, name the tension.

## Phase 3: Presentation and Challenge

Present the synthesized documents to the user for review. This is not "does this look right?" — it's adversarial validation.

### Challenge the User's Own Docs

After presenting the synthesis:

1. **"I noticed you said X but also Y — which is it?"** — Surface contradictions you found
2. **"Your non-negotiable #3 would prevent doing Z — is that intentional?"** — Test consequences
3. **"This vision implies A, B, and C as components. Is that the right decomposition?"** — Verify the structure matches the vision
4. **"v1 ships X, but that depends on Y which is deferred. How do you handle that?"** — Find dependency gaps

### Iterate Until Stable

The user should read the docs and feel: "Yes, this is what I mean, but sharper than I could have said it."

If they say "this isn't quite right" — don't patch. Ask *why* it's wrong, return to the relevant interview track, and re-synthesize.

## Phase 4: Independent Review

See `references/review-protocol.md` for the subagent review process and its stop rule (first clean round, or two rounds). Generated docs must be reviewed by independent agents before being committed.

## Anti-Patterns in Consultative Bootstrapping

- **Template-filling** — Handing the user templates and saying "fill these in." This produces bureaucratic docs, not doctrine.
- **Accepting first answers** — The first answer to "what is this?" is usually a feature list. Push deeper.
- **Writing for the LLM** — Doctrine is for humans first. If it reads like a system prompt, rewrite it.
- **Skipping the NOT** — What a project is NOT is often more valuable than what it is. Always extract this.
- **Consensus without tension** — If everything sounds harmonious, you haven't found the trade-offs yet. Every real project has tensions.
