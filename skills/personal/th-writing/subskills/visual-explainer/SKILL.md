---
name: visual-explainer
description: >
  Use when a blog post or outline explains something the reader has to
  picture, simulate, or compare in their head, and the job is to brainstorm,
  plan, or build the figures, diagrams, simulations, or interactive demos that
  carry that explanation: explorable-explanation craft, every aid with a
  static fallback.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-07"
compatibility: Verifying a built figure needs uv plus Playwright Chromium (scripts/shot.py --install-browser on first use).
---

# Visual Explainer

Find where a post asks the reader to run a model in their head, and put the
model on the page instead.

The craft comes from the explorable-explanation writers (Bret Victor, Bartosz
Ciechanowski, Sam Rose, Red Blob Games, Nicky Case, Distill and others; study
list in [references/patterns.md](references/patterns.md)). What changed is the
cost: a simulation or interactive figure used to take the author days, and an
agent can sketch ten candidates and build three in one session. Authoring cost
no longer filters ideas, so reader attention has to. Generate widely, cut hard.

## Use This Skill When

- A draft or outline explains a mechanism, algorithm, system, trade-off, or
  counterintuitive result and prose alone is doing the work
- The author asks what could be shown instead of told, or wants a figure,
  diagram, simulation, or interactive demo for a post
- The editor's visual-pacing step flagged an explanation gap worth more than
  a pull-quote

Sample phrasings: "what could I visualize in this post", "brainstorm figures
for this draft", "make this explanation interactive", "build a demo for this
section", "how would Ciechanowski explain this".

## Do Not Use This Skill For

- Judging the prose (narrative, tone, facts): [editor](../editor/SKILL.md)
- Making the post build: [formatter](../formatter/SKILL.md)
- App UI, dashboards, product surfaces: `/th-design`
- A chart of real data where form is the only question: `/dataviz` directly

## Core Ideas

Apply all ten to every aid proposed or built. Each names the writers who
demonstrate it.

1. **Change the mental model.** State what the reader believes before the aid
   and after. No difference means decoration: cut it. (Victor)
2. **Concrete first, then climb.** One specific instance; then vary it over
   time; then over a parameter; then show all cases at once. Never open on
   the general form. (Victor's ladder of abstraction)
3. **Build up one complication at a time.** Start with the smallest version
   that works, show it failing, then add the part that fixes it. The failure
   is what makes the next part feel necessary. (Ciechanowski, Rose)
4. **Many small figures, not one dashboard.** Each figure isolates one idea
   with one or two controls. A sandbox with every control belongs at the end,
   after the reader knows what each control means. (Red Blob Games, Case)
5. **Predict, manipulate, see.** Have the reader commit to a guess before the
   reveal; a wrong guess is what makes the result stick. Make reset and
   side-by-side comparison one action. (Case)
6. **One visual vocabulary.** The same thing has the same colour, shape, and
   name in every figure, in the prose, in code, and in equations. Linked
   views of one state beat separate figures. (Schaedler, Ciechanowski)
7. **Manipulate the thing itself.** When the subject is spatial, the reader
   drags the object, not a slider that stands for it. (Red Blob Games)
8. **Show the process and its internal state**, not only the result: the
   frontier, the queue, the intermediate values. (Bostock, Red Blob Games)
9. **Compute, don't draw.** Figures run the real algorithm or model on real
   or clearly labelled illustrative inputs. A hand-placed picture of what the
   author expects is a claim nobody checked.
10. **The prose stands alone.** Most readers only scroll. Every aid shows its
    point at rest, without interaction, and has a static fallback. Many of
    the best explanations are static (Evans, Alammar, Appleton, Olah); pick
    interaction only when the reader's own choice of input is what teaches.

## Workflow

1. **Read the whole post or outline.** Note the platform (MD or MDX, bundle
   directory, existing figure components) and any visual style already set.
   An outline is a better input than a finished draft: figures chosen early
   shape the prose around them.
2. **Map the explanation gaps.** List each place the reader must picture,
   simulate, or compare something unaided. Signals: "imagine", "suppose",
   "it depends on", "eventually", "in contrast", a formula with no instance,
   a claim that sounds wrong, three paragraphs describing motion or state.
   State the one-sentence insight each gap needs to land.
3. **Diverge.** For each gap produce at least three candidate aids on
   different rungs of the fidelity ladder, one of them static. Load
   [references/patterns.md](references/patterns.md) here: it maps gap signals
   to patterns and lists the ladder. This is the step an agent is cheapest
   at; do not self-censor yet.
4. **Converge.** Run each candidate through core idea 1 and the cut tests in
   patterns.md. Keep the lowest rung that produces the change. Rank across
   the post by reader value, and keep few: one strong figure per major idea,
   with a shared vocabulary across them.
5. **Report the plan** in the format below. If the ask was to brainstorm or
   plan, stop here.
6. **Build**, when asked to build or generate: load
   [references/building.md](references/building.md) for the build target,
   implementation rules, and embedding. New figures land as new files beside
   the post; add the embed at the agreed insertion point.
7. **Verify by looking.** Render every built figure with
   [scripts/shot.py](scripts/shot.py) and view the screenshots; a figure not
   seen is unverified, and say so if rendering was impossible. Check
   displayed numbers against the model run headless.

Boundaries: never rewrite the author's prose. When a figure makes a paragraph
redundant or needs a lead-in sentence, say so as a suggestion with location.
Never plot invented numbers as if measured.

## Plan Report

Write for the author, in complete sentences; they have not seen your working.

```text
Visual Plan: "{title}"
Thesis the visuals serve: {one sentence}
Shared vocabulary: {entities and their colour/shape/name across all figures}

Recommended ({N})
{n}. {name} — {section heading, after which paragraph}
   Gap: {what the reader currently has to do in their head; quote the trigger}
   Insight: {the one sentence the reader should leave with}
   Aid: {pattern, ladder rung, what is shown at rest, what the reader can change}
   Static fallback: {what a non-interacting reader sees}
   Build: {target and rough size; data or model it is computed from}
   Prose it enables: {paragraph that can shrink, or lead-in needed} (suggestion)

Considered and cut
{candidate} — {why it failed the tests}

Order to build: {ranked by value per effort, with the single best first}
```
