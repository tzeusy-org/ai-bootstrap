---
name: frontend-design
description: Use when building or restyling web components, apps, landing pages or dashboards with a distinct design and working frontend code.
license: Complete terms in LICENSE.txt
metadata:
  owner: tze
  authors:
    - Anthropic (upstream)
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
---

# Frontend Design

Local adaptation of Anthropic's frontend-design skill. Follow the project's
design system and [design-bar](../design-bar/SKILL.md) throughout.

## Use This Skill When

- Building a new web page, component, artifact, or app shell that needs a
  committed aesthetic direction
- Restyling or beautifying an existing web UI that reads as generic
- The ask is execution ("build/style this"), not judgment ("review this")

Example trigger phrasings: "build this page", "style this component", "make
this look less generic", "design a landing page", "beautify this dashboard".

## Do Not Use This Skill For

- Judging whether a design is good — [design-bar](../design-bar/SKILL.md) and
  the sibling bar subskills
- Deep iterative polish in a project wired for `impeccable` — the router's
  "External craft skills" section
- Figures, editable local pages and chart construction follow the
  [router](../../SKILL.md#adjacent-workflows)

## Build and verify

1. Identify the audience, primary action, expected data and technical
   constraints. Inspect adjacent screens, tokens and components. Choose a
   visual direction that supports the task and name the decision that
   distinguishes this surface, such as a compact comparison grid for operators.
2. Implement the working flow in the project's stack. Reuse controls and
   semantic color tokens. Set a legible type hierarchy and responsive spacing
   around the primary action. Add motion only to explain state or spatial
   changes, with an equivalent reduced-motion path.
3. Exercise loading, empty, error and success states with representative
   content. Check narrow and wide layouts, keyboard completion, visible focus,
   theme contrast and feedback under delay. Verify repeated actions are safe.
4. Run the [String Audit and Filmmaker's Checklist](../../references/llm-ui-smells.md)
   on the result. Remove details that obscure the task. Report what you
   tested and any remaining runtime checks.
