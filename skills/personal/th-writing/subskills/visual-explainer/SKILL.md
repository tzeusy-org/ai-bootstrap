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
    - OpenAI Codex
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-12"
compatibility: Verifying a built figure needs uv plus Playwright Chromium (scripts/shot.py --install-browser on first use).
---

# Visual Explainer

Find where a post asks the reader to run a model in their head, and put the
model on the page instead.

For an agreed figure, confirm the intended insight, insertion point and
static fallback, then go directly to build and verification. Use the full
exploration below when the author wants options.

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
- A chart of real data where form is the only question: `/dataviz` when available, otherwise the project chart conventions.

## Core Ideas

Use the principles relevant to the chosen medium.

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
3. **Diverge.** For unresolved gaps compare plausible aids, including a
   static option. Load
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
7. **Verify by looking.** Render trusted standalone HTML or SVG with
   [shot.py](scripts/shot.py). Use the site build and preview for components.
   Inspect the rendered variants and compare values to the model. State
   which checks could not run.

Boundaries: never rewrite the author's prose. When a figure makes a paragraph
redundant or needs a lead-in sentence, say so as a suggestion with location.
Never plot invented numbers as if measured.

## Plan Report

Lead with the recommended figure and reader insight. Give placement,
what it shows at rest, interaction, data or model, build target and static
fallback. Explain rejected alternatives only when the trade-off matters.
Report verification for builds. Suggest surrounding prose changes separately.
