---
name: th-design
description: >
  Use for UI/UX design, review and frontend implementation across web,
  terminal and CLI surfaces. Covers accessibility, responsiveness,
  discoverability, density, visual consistency, in-app AI assistants (“Ask AI”,
  copilots, WebMCP), local presentation pages, Excalidraw diagrams, flowcharts,
  Mermaid conversion, and editable HTML embeds.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
    - Claude Fable 5.2
    - Claude Opus 5.6
  status: active
  last_reviewed: "2026-12-24"
compatibility: Diagram conversion and rendering use uv, Python 3.11+ and Playwright Chromium. The editor and fonts are bundled.
---

# TH Design

Start with the requested outcome. For user surfaces, locate the project's
design-language spec, doctrine and tokens in that order. Cite applicable
rules before general defaults. Keep reviews read-only, including when a
subskill recommends an immediate fix. Assign corrections to the author.

## Routing table

Load internal subskills lazily, usually one or two. Resolve paths relative
to this file. If the index looks stale, inspect `subskills/*/SKILL.md`
frontmatter. If nothing fits, answer directly or clarify the outcome.

| Request | Workflow |
|---|---|
| “Review this UX” or walk through a flow, spec or mockup. Resolve tradeoffs, severity or scope. | [design-bar](subskills/design-bar/SKILL.md) |
| “Is this too dense?” Organize a screen, copy, form or validation feedback. | [information-design](subskills/information-design/SKILL.md) |
| Choose colors, type, spacing or motion. Establish a design system or check consistency. | [visual-language](subskills/visual-language/SKILL.md) |
| “Make this feel faster.” Set latency budgets, handle repeated submissions, caching or interruptions. | [interaction-speed](subskills/interaction-speed/SKILL.md) |
| “Nobody finds this feature.” Add shortcuts, a command palette, CLI help or contextual actions. | [discoverability](subskills/discoverability/SKILL.md) |
| “Add Ask AI to Ctrl+K.” Design or review an in-app assistant that answers, navigates or acts, or make an app usable by browser agents. | [ask-ai](subskills/ask-ai/SKILL.md) |
| Check keyboard access, focus, contrast, reduced motion or screen-reader support. | [accessibility](subskills/accessibility/SKILL.md) |
| “Build or restyle this dashboard.” Implement product UI with its own design. | [frontend-design](subskills/frontend-design/SKILL.md) |
| Draw a flowchart, convert Mermaid, export an Excalidraw file or embed an editor in an existing site. | [excalidraw-diagram](subskills/excalidraw-diagram/SKILL.md) |
| “Show me this plan as a page.” Present Markdown with diagrams that save edits to disk in a fixed local template. | [viz](subskills/viz/SKILL.md) |

For AI-authored UI, load [UI smells](references/llm-ui-smells.md) when
checking copy or decoration. Apply design-bar to changes to the viz template.

## Adjacent workflows

- A figure for a blog post goes to `/th-writing` visual-explainer.
- For chart construction, use `/dataviz` if installed. Otherwise follow local
  chart conventions and libraries. Keep app-wide color meanings and check
  hierarchy and accessibility.
- Use `/th-engineering` for code quality and diagnosing a measured regression.

## External craft skills

For iterative frontend polish, use `~/.agents/vendor/impeccable/SKILL.md`
only when available and the project has its `.agents/skills/impeccable/`
loader and PRODUCT.md/DESIGN.md conventions. Otherwise use frontend-design.
Both follow the project's design system and design-bar.

## Independent reviews

Handle narrow questions and single flows inline. For multiple screens or
flows spanning three or more domains, delegate only when authorized and
useful. Split by independent scope, cap at three reviewers or the available
capacity, and cover remaining checks locally. Give each reviewer the
absolute subskill path, exact surfaces and flows, and read-only scope.
Request all evidenced findings with location, impact and proposed fix,
plus unverified checks. Stop after the assigned pass. Reconcile duplicates
and tradeoffs against design-bar before reporting.
