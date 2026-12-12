---
name: visual-language
description: >
  Use when choosing or reviewing colors, typography, spacing, component styling,
  or motion/animation for a user surface — establishing consistent visual
  semantics, bootstrapping a project design system (tokens, scales, recorded
  meanings), judging whether an animation is justified, or auditing a UI for
  visual drift and inconsistency.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
---

# Visual Language

Color, type, spacing, and motion. The bar: **clean and consistent** — color is
welcome, but every visual choice carries one meaning everywhere, and motion
exists only to communicate.

## Use This Skill When

- Picking a palette or assigning colors to states, categories, or actions
- Auditing a UI for visual drift: same concept styled differently, or same
  style meaning different things
- Judging whether an animation or transition should exist
- Setting typography, spacing, radius, or elevation conventions
- Bootstrapping a design system for a project that has none

Example trigger phrasings: "pick colors for this", "is this consistent", "is
this animation necessary", "this UI looks messy", "set up design tokens",
"set up a design system".

## Do Not Use This Skill For

- What content appears and at what density —
  [information-design](../information-design/SKILL.md)
- Contrast ratios and non-color signaling as compliance concerns —
  [accessibility](../accessibility/SKILL.md) (this skill still forbids
  inaccessible choices)
- For chart construction see the [router](../../SKILL.md#adjacent-workflows).
  Flag conflicts with the app's color meanings here.

## Reviewable Expectations

### Color

- One hue, one meaning, everywhere: red = destructive/error, green =
  success/healthy, yellow/orange = caution, one accent hue = interactive.
  A hue reused with a second meaning is a defect.
- Adding a color = adding a meaning. Name it and record it (tokens, style
  guide, or a comment block if that's all the project has). Unnamed one-off
  hex values are drift.
- Color is welcome and encouraged where it encodes information (status,
  category, severity) — but never as the *only* channel; pair with icon,
  label, or position ([accessibility](../accessibility/SKILL.md)).
- Neutrals carry structure and layout; saturated hues appear only on
  interactive affordances and status/severity/category marks. A saturated
  hue on a decorative or non-semantic background is a finding.
- A gradient should convey information a solid color cannot.
- Use tokens/variables, not literals, so light/dark themes stay one mapping
  away.

### Consistency

- One spacing scale, one type scale (≤2 families, few sizes), one
  radius/shadow vocabulary per product. New values join the scale or don't
  ship.
- The same control looks and behaves identically everywhere: a primary button
  on one screen is a primary button on all screens. Same for empty states,
  errors, and loading treatments.
- Novelty needs a reason: a deviation from the established pattern is either
  justified in review or reverted.
- Keep icon weight and style consistent. Choose treatments that fit the
  domain and leave content clear. For decorative panels, icon clutter and
  generic palettes, see [visual examples](../../references/llm-ui-smells.md#visual-layout--telemetry-smells).

### Motion

- Animation exists only to communicate: where something came from or went
  (spatial continuity), that state changed (a toggle, a completed async
  action), or where attention is needed. Decoration, delight-loops, parallax,
  and animated page furniture are defects.
- Reserve badges for exceptional or changing states. Animate only to
  signal ongoing work. See [telemetry examples](../../references/llm-ui-smells.md#5-pulsing-badges--fake-telemetry).
- Budget: transitions ~100–200ms, ease-out; never longer on a path the user
  hits repeatedly. An animation the user waits *through* twice a minute is a
  latency bug ([interaction-speed](../interaction-speed/SKILL.md)).
- Motion never blocks input. Reduced-motion compliance is owned by
  [accessibility](../accessibility/SKILL.md); design every animation so its
  instant-state fallback loses no information.
- When in doubt, no animation. The absence of an animation is never a defect;
  an unjustified one always is.

## Establishing a Design System

During review, identify missing conventions, apply design-bar defaults
and offer to establish a system as separate work. When creating one is in
scope, use the project's existing structure and stop at the approved layer.

1. **Token file** — palette as named variables with semantic names
   (`--color-danger`, not a bare hex), one spacing scale, one type scale,
   radius/shadow vocabulary. Place it where the stack already looks
   (`tokens.css`, `theme.ts`, Tailwind config). Seed from the de facto values
   in use, not from scratch — record reality first, then correct drift.
2. **Meanings** — each color's single meaning recorded next to its token; a
   token without a stated meaning is future drift.
3. **Doctrine, if the project keeps docs** — settled decisions (theme
   commitment, accessibility floor, motion policy) in a DESIGN.md or
   `about/` doc.
4. **Specification** — if the project governs design through specs, use
   its workflow to propose requirement changes before implementing them.
   A review alone never authorizes a new normative spec.

## Review Method

1. Inventory: list every color, font size, spacing value, and animation in
   scope (grep styles/tokens where possible — cite file:line).
2. For each color: state its meaning; flag hues with two meanings or meanings
   with two hues.
3. For each animation, gradient or status badge, identify the state or
   hierarchy it communicates. Flag any that add no information.
4. Diff same-concept components across screens; flag divergence.

No built UI yet? Apply the same expectations to the spec's described
styling; evidence cites the spec section or screen region.

Findings cite the element and expectation violated; conflicts with density or
accessibility resolve via [design-bar](../design-bar/SKILL.md) biases.
