# Review Protocol: Subagent-Based Independent Review

Generated shape docs must be reviewed by independent agents to catch context bias — the same LLM that wrote a doc overlooks its own blind spots.

## Why Independent Review Matters

An LLM that writes vision.md then reviews it is primed by its own generation context. It will:
- Overlook gaps it didn't think of during generation
- Accept its own framings as natural rather than questioning them
- Miss cross-doc contradictions because it holds the "intended meaning" in context

Independent review breaks this — give a fresh agent only the document, not the generation context.

Generation is different. Independence matters for review; for drafting, a warm owner session that holds the interview beats cold pillar workers on both cost and fidelity. Partition generation only when a pillar's investigation would flood the owner's context.

## Generation And Curation Partitioning

When investigation load justifies dispatch (see above), use one investigation/refinement subagent per pillar, or per coherent doc cluster within a pillar:

- `heart-and-soul/vision.md` → one doctrine worker
- `legends-and-lore/rfcs/0001-*.md` + review notes → one contracts worker
- `lay-and-land/components.md` + `data-flow.md` → one topology worker
- `craft-and-care/engineering-bar.md` + `testing-and-verification.md` → one standards worker

Don't split so aggressively the coordinator spends more time stitching than the workers save. Targeted context windows, not maximal fan-out.

## Review Architecture

<!-- [DIAGRAM: review-architecture]
Style: conceptual, simple. Use /th-engineering (excalidraw-diagram).
Layout: vertical pipeline with fan-out and convergence.
Elements:
  - Top: hero rectangle "Generator Agent" labeled "(most capable model, high effort)", warm/primary color
  - Arrow down labeled "produces draft document"
  - Fan-out to 3 parallel review agents (side-by-side rectangles, all in a cool/secondary color):
    - "Review Agent 1: Coherence" — subtitle "fresh context, no generation history"
    - "Review Agent 2: Adversarial" — subtitle "fresh context, no generation history"
    - "Review Agent 3: Cross-Pillar" — subtitle "fresh context, reads all pillars"
  - Each has a downward arrow labeled "findings"
  - Convergence: all 3 findings arrows merge into a single arrow pointing down
  - Bottom: "Generator Agent: incorporates findings, revises" — same color as top
  - Dashed cycle arrow from bottom back to the fan-out, labeled "Second and last round, only if a must-fix finding remains"
Argument: Independence is the key — review agents have NO access to generation context. The fan-out ensures parallel, unbiased evaluation.
-->

## Subagent Specifications

Every review prompt below ranks each finding **must-fix** or **optional**, with
its confidence, and may return a clean verdict that cites what was checked. A
finding is must-fix only when leaving it would make a check, a test or a
decision go wrong.

### Review Agent 1: Coherence Review

**Prompt pattern:**
```
You are reviewing a project shape document. You have NOT seen the conversation
that produced this document. Read it with completely fresh eyes.

Document type: [heart-and-soul/vision.md | legends-and-lore/rfc | etc.]
Document: [full content]

Evaluate:
1. CLARITY — Can a new contributor understand this without additional context?
   Flag any sentence that requires insider knowledge to parse.
2. COMPLETENESS — Are there obvious questions this document should answer but doesn't?
   List them.
3. INTERNAL CONSISTENCY — Does the document contradict itself anywhere?
   Quote the contradicting passages.
4. TESTABILITY — For each principle/rule/requirement: could you write a test or
   construct a scenario that would detect a violation? If not, it's too vague.
5. VOICE — Does this read like doctrine (human-authored conviction) or like
   LLM-generated filler? Flag any passage that sounds generic or platitudinous.

Output format:
- PASS items (brief)
- FINDINGS (numbered, with quoted evidence and specific fix suggestions)
- VERDICT: ACCEPT / REVISE (each finding ranked must-fix or optional)
```

### Review Agent 2: Adversarial Review

**Prompt pattern:**
```
Review this document adversarially. Other agents will treat it as
constitutional, so a flaw that survives here propagates into every
downstream spec and plan. You have not seen the conversation that produced
it. Report only findings you can evidence from the document, including
what it omits; an attack vector that comes up clean is a valid result, so
say what you checked rather than inventing a finding.

Document type: [type]
Document: [full content]

Attack vectors:
1. CONTRADICTIONS — Find statements that conflict with each other.
2. ESCAPE HATCHES — Find principles that are so vague they permit anything.
   A good non-negotiable has a clear violation case.
3. MISSING TRADE-OFFS — Find places where two goals are stated without
   acknowledging the tension between them.
4. SCOPE LEAKS — Find places where v1 scope implicitly requires deferred items.
5. WISHFUL THINKING — Find claims about the system that aren't grounded in
   technical reality (e.g., "real-time" without latency budgets).
6. CARGO CULT — Find principles copied from other projects that don't fit this one.

For each finding, provide:
- The specific text
- Why it's a problem
- A concrete question the author should answer to fix it

VERDICT: ACCEPT or REVISE. Rank every finding by downstream damage if
unfixed, and name each one that must be fixed before acceptance.
```

### Review Agent 3: Cross-Pillar Review

Only run this when more than one pillar exists. This agent reads every pillar the project has.

**Prompt pattern:**
```
You are reviewing the coherence BETWEEN project shape documents.
Read all of the following documents, then evaluate their alignment.

Documents:
- [about/heart-and-soul/vision.md]: [content]
- [about/craft-and-care/...]: [content]
- [about/legends-and-lore/rfcs/...]: [content]
- [about/lay-and-land/components.md]: [content]
- [openspec/...]: [content if exists]

Evaluate:
1. TRACEABILITY — Can every RFC design decision trace to a doctrine principle?
   List decisions with no doctrine backing. A principle with no RFC is not a
   finding: RFCs exist only for hard-to-reverse or cross-component decisions.
2. SCOPE ALIGNMENT — Does the v1 scope match what the RFCs and specs define?
   Are there RFCs or specs for deferred features?
3. TOPOLOGY-DOCTRINE FIT — Does the component map reflect the architectural
   principles? If doctrine says "X must never Y," does the topology enforce that?
4. EXECUTION FIT — Do the doctrine, RFCs, specs, and topology imply verification,
   observability, review, compatibility, documentation, or maintenance obligations
   that are made explicit in `craft-and-care`? List missing or weakly specified standards.
5. VOCABULARY — Are terms used consistently across documents? Flag any term
   that means different things in different pillars.
6. GAPS — What questions does a new contributor still have after reading all of these?
7. DEAD WEIGHT — Which documents or sections let no check, test or decision
   happen that could not happen without them? Name them for deletion.

Output: cross-pillar issues ranked must-fix or optional, each with affected documents and fix guidance.
```

## Execution Protocol

### For New Projects (bootstrapping)

1. **Generate** — consultative bootstrapping protocol per document, in the owner's warm session; split a pillar out only under the flooding exception above
2. **Review** — once the draft stabilizes, run one fresh reviewer with
   Coherence + Adversarial lenses; split the lenses only for high-risk or
   contested artifacts
3. **Revise** — fix must-fix findings; apply optional ones only when cheap
4. **Cross-review** — Review Agent 3, only when more than one pillar exists
5. **Present** — reviewed docs + summary of what changed during review

### For Existing Projects (maintenance)

1. **Detect drift** — code diverges from docs → flag for review
2. **Update** — rewrite the affected sections in the owner's session; split by pillar only when one pillar's investigation would flood it
3. **Review the delta** — one fresh reviewer applies Coherence + Adversarial to
   the changed sections only
4. **Cross-check** — Review Agent 3 if the change alters a cross-pillar contract
5. **Present** — diff + review findings

### Stop Rule

One rule for every prose review in this package: bootstrap, maintenance, and
doctrine amendment.

- A **clean round** is one in which no reviewer ranks a finding must-fix.
- Stop at the first clean round, or after **two rounds**, whichever comes
  first, then return to the owner. After the cap, hand over the open must-fix
  findings instead of a third draft: two rounds without a clean one means the
  problem is upstream (unclear intent), so return to the interview.
- Optional findings never start another round.
- A further round runs only when the owner asks for one.

## Model Configuration for Review Agents

- Capable model at `medium` effort — evaluating, not generating
- Key requirement: **fresh context** — review agent must NOT see the generation conversation
- Use `Agent` tool with a clean prompt (no history) for independence
- Do not batch unrelated pillars into one reviewer. Combining review lenses on
  one coherent artifact is encouraged; combining unrelated artifacts is not.

## Fallback When Subagents Are Unavailable

Do **not** skip review. Lite fallback:

1. **Coherence pass** yourself using Review Agent 1 criteria
2. **Adversarial pass** yourself using Review Agent 2 criteria
3. Summarize top unresolved risks explicitly
4. Present doc + risks to user for validation before treating it as settled

Weaker than true independent review — say so plainly. The fallback preserves rigor by making review modes explicit rather than silently collapsing generation and review.

## Anti-Patterns

- **Self-review** — generator reviewing its own output in-context. Catches typos, not blind spots.
- **Rubber-stamp** — "looks good" without evidence. A clean verdict cites what was checked and why it holds; findings invented to look useful are the same failure inverted.
- **Review without mandate** — running reviews but not incorporating findings. Every REVISE must be addressed or explicitly overruled by the user.
- **Review without a stop** — polishing past the first clean round, or running a third round uninvited. Apply the stop rule.
