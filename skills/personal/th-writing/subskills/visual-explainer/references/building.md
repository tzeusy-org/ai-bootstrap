# Building

Load when asked to build a figure from an approved or self-evident plan:
choosing the build target, implementation rules, embedding, verification, and
hand-offs. Static guidance; no write-back needed.

## Build target

Decide from the post's platform, checked in this order. Follow an existing
figure convention in the site before inventing one.

| Platform evidence | Static figure | Interactive figure |
|---|---|---|
| MDX with site components | SVG or image in the post bundle | Component in the site's own framework, imported by the post |
| Plain Markdown with raw HTML allowed | SVG or image in the post bundle | Self-contained `.html` in the bundle, embedded by iframe or the site's shortcode |
| Unknown or not yet chosen | SVG plus PNG beside the post | Standalone `.html` prototype beside the post; report how to embed, do not guess |

Name files for what they show (`queue-backlog-vs-arrival-rate.html`), not
`figure1`. Every interactive figure ships with its static fallback image in
the same change.

## Order of work

1. Write the model first, separate from drawing: a pure step or compute
   function with a seeded random source. Run it headless (`node file.mjs`)
   and check its output against a value known from the post or from theory.
   This is what makes the figure computed, not drawn.
2. Draw the resting state as a static figure. This is the fallback, and often
   the finished aid.
3. Add the one control. Then stop and re-run the cut tests in
   [patterns.md](patterns.md) before adding anything else.
4. Capture and view (below). Fix what the screenshot shows, not what the code
   suggests.

## Implementation rules

Each rule carries its reason; drop a rule only when its reason does not hold.

- **No dependencies for a single figure.** Plain JS with SVG, or canvas when
  hundreds of things move. A CDN import is how an explorable stops working in
  three years. Use the site's chart library for real data.
- **One state object, one `render(state)`.** Controls mutate state and call
  render. This is what keeps linked views in step and makes reset trivial.
- **Seeded randomness.** The prose refers to what the reader sees; an
  unseeded figure makes the prose wrong on reload.
- **Shows the point at rest.** No blank canvas behind a start button. Initial
  state is chosen to be the most instructive one.
- **Animation runs only in view, and can be paused.** Start on
  IntersectionObserver, stop when off screen. Under
  `prefers-reduced-motion`, start paused and offer a stepper.
- **Native controls.** `<input type="range">` and `<button>` give keyboard and
  screen-reader support for free. Label each with the variable name the prose
  uses, its unit, and its current value. Anything draggable also has a
  keyboard path.
- **Reset is always present** on anything the reader can change, and
  comparison keeps the previous state visible instead of replacing it.
- **One palette per post.** Same entity, same colour, in every figure and in
  the prose's name for it. Never colour alone: pair with shape, label, or
  position. Follow the site's light and dark themes.
- **Fits a phone.** Works at 360px wide, touch targets 44px, no hover-only
  information.
- **Caption states the takeaway**, so the figure works for a reader who never
  touches it. Alt text says what is shown and what it demonstrates.
- **Honest inputs.** Real data or a real model. Label illustrative numbers
  "illustrative". State simplifications in the caption (for example "service
  times are constant here").

## Verify by looking

[`scripts/shot.py`](../scripts/shot.py) captures a local HTML or SVG file at
desktop and phone widths and reports console errors. Resolve the path from
this package, not the working directory.

```bash
uv run <this-package>/scripts/shot.py --install-browser        # first use only
uv run <this-package>/scripts/shot.py figure.html
uv run <this-package>/scripts/shot.py figure.html --action 'fill:#rate=0.9' --action 'click:#step'
```

Each invocation creates a unique run directory under the output parent.
It prints one line per screenshot and one per console error, and exits
non-zero on any page error. Then open the PNGs and check:

- the resting state makes the point without interaction;
- nothing overlaps or clips at 360px;
- after each `--action`, the picture changed the way the prose says it does;
- numbers on screen match the headless model run;
- with `--reduced-motion`, the figure is still and still informative.

A site component that cannot open as a standalone file is verified through
the site's own dev server and build; if neither can run here, report the
figure as unverified and say what was not checked.

## Hand-offs

- Chart form, colour, and axes for real data: use `/dataviz` if available or local chart conventions.
- Architecture, flow, or concept diagrams: the `excalidraw-diagram` subskill
  of `/th-engineering`.
- Interaction quality, accessibility depth, motion: `/th-design`.
- After figures land, the post still needs the [editor](../../editor/SKILL.md)
  pass (do the captions and surrounding prose now agree?) and the
  [formatter](../../formatter/SKILL.md) pass (assets, alt text, MDX safety).
