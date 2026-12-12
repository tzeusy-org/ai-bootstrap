---
name: editor
description: Deep editorial review for publication readiness — narrative, structure, scannability, factual risk, tone, and reader usefulness. No silent rewrites.
metadata:
  owner: tze
  authors:
    - tze
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
---

# Editorial review

Give a read-only assessment. Preserve the author's voice and label uncertain
style issues. Cite the heading and a brief excerpt for each finding. Suggest
concrete changes without silently rewriting prose.

## Resolve and inspect

Apply the [post checks](../../references/publishing.md). If metadata is
malformed, continue wherever the body can still be read reliably.

## Establish intent

Infer (do not ask unless ambiguous):
- Post type: `{personal story, tutorial, opinion, travelogue, review, medical/health journey, other}`
- Likely target reader: `{general, peers, future patients, niche experts}`
- Primary reader goal: `{learn, decide, be reassured, replicate, be entertained}`

Use this to tailor editorial recommendations (e.g., checklists/timelines for medical journeys).

## Narrative & structure review

Evaluate:

**Opening hook**
- Flag generic throat-clearing or delayed stakes.
- Suggest a stronger hook using existing material (don’t rewrite, propose options).

**Logical flow / ordering**
- Identify sections that are out of order or would read better swapped.
- Provide a suggested outline using the author’s existing headings.

**Heading hierarchy & scannability**
- Flag long blocks without headings.
- Recommend a “reader map” if >1200 words:
  - 4–6 bullets summarizing what’s ahead.

**Conclusion**
- Check that the ending lands a takeaway or “what now”.
- Suggest a closing paragraph structure if needed.

## Repetition & redundancy detection

Flag:
- repeated claims stated multiple times across the post,
- repeated phrases/frames (e.g., “delay as long as possible” repeated in multiple sections),
- back-to-back paragraphs with the same rhetorical move (“I then…” x3+).

For each:
- quote both instances,
- recommend “merge / keep one / shorten later reference”.

## Factual risk & hedging review (non-academic, high value)

Identify absolute, numerical, comparative, contested and time-sensitive
claims. Separate personal experience from general advice. Prioritize
load-bearing claims by consequence to readers. For each, identify the
evidence needed and suggest a citation, qualification or correction.

## Check the evidence

When research is allowed, use available search and retrieval tools to
inspect relevant primary sources. Avoid disclosing private draft material
or identifying details in queries. Cite direct links, distinguish disagreement
from uncertainty and explain any caveats. Account for every material claim,
including those left unverified because of limits or unavailable tools.

## Tone and usefulness

Flag misleading assurances, unexplained assumptions or humor that may
misfire. For personal health narratives also use the
[health journey checklist](references/health.md).

## Visual pacing & asset plan (editorial)

Beyond “add images”, propose:
- **What** visual to add (timeline table, diagram, pull-quote, callout)
- **Where** to place it (after which paragraph/heading)
- **Why** (what it clarifies)
- Optional: a draft caption + draft alt text (short)

Flag any wall-of-text stretch >300 words without a visual break and propose one visual break.

**Explanation gaps.** Separately from pacing, flag each place the reader must picture, simulate, or compare something unaided: “imagine/suppose”, “it depends on”, a process narrated over several paragraphs, a formula with no worked instance, a claim that sounds wrong. For each, name the one-sentence insight a figure would have to land, and judge any existing figure by whether it changes the reader's mental model or only decorates. Do not design the figures here: if there are two or more gaps, or any that prose cannot close, recommend a follow-up pass with the sibling [visual-explainer](../visual-explainer/SKILL.md) subskill, which brainstorms and builds them.

## Spelling, grammar, and typos (NO auto-correct)

Scan for:
- typos, grammar issues, tense inconsistencies, ambiguous pronouns
- but respect wordplay and casual tone

For each flagged item:
- include the full sentence,
- suggest correction (do not apply automatically),
- label “possibly intentional” when uncertain.

## Report

Lead with the readiness verdict and what most affects it. Group findings
by severity, then list evidence gaps and verification performed. Include
word count and estimated reading time at 220 words per minute. For a clean
review, state what was checked and any remaining limits briefly.
