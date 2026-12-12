---
name: th-writing
description: >
  Use for blog post review, explanatory figures and publish preparation.
  Triggers include "critique this draft", "what could I visualize here",
  "build a demo for this post" and "fix the frontmatter".
metadata:
  owner: tze
  authors: [tze, Claude Fable 5, Claude Fable 5.2, OpenAI Codex]
  status: active
  last_reviewed: "2026-12-12"
---

# TH Writing

Choose the requested result. Load one internal subskill per phase from
this package. Resolve links relative to this file.

| Request | Subskill | Scope |
|---|---|---|
| Critique or assess readiness | [editor](subskills/editor/SKILL.md) | Report narrative, evidence, reader and tone issues without editing. |
| Explain an idea visually | [visual-explainer](subskills/visual-explainer/SKILL.md) | Plan or build figures beside the prose. Prefer an early pass when the outline can still change. |
| Format a post or fix a build | [formatter](subskills/formatter/SKILL.md) | Mechanical changes only. Preserve meaning and voice. |

For a full publish-preparation pass, review first, then format. Carry the
[post checks](references/publishing.md) forward and verify affected items.
Report unresolved editorial decisions. Publishing requires separate authority.

For a new post, draft first. Use general writing guidance for other prose,
`/th-engineering` documentation for codebase docs, and `/th-design` for
product UI or a standalone review page.
