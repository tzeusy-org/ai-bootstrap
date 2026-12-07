---
name: th-writing
description: >
  Use for any work on a blog post — deep editorial review for publication
  readiness (narrative, structure, scannability, factual risk, tone),
  brainstorming and building the figures, diagrams, simulations, and
  interactive demos that explain its ideas, or mechanical publish-hardening
  (frontmatter, MD/MDX safety, scaffolding, asset hygiene). Triggers: "review
  my blog post", "edit this post", "is this post ready to publish", "what
  could I visualize here", "brainstorm figures for this draft", "make this
  explanation interactive", "format this post for the blog", "fix the
  frontmatter", "make this MDX build".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-07"
---

# TH Writing

Superskill router for blog-post work. Three subskills live under `subskills/`,
each a complete skill package, discovered lazily — load **at most one**
subskill body per task.

The split is by what gets changed: the editor changes nothing and reports
findings on the prose; the visual explainer adds figures beside the prose and
never rewrites it; the formatter changes files mechanically with minimal
editorial judgment.

## Routing table

| Task intent | Subskill | Typical trigger |
|---|---|---|
| Editorial review for publication readiness: narrative, structure, scannability, factual risk, tone, reader usefulness. Findings only — no silent rewrites. | [subskills/editor/SKILL.md](subskills/editor/SKILL.md) | "review/edit my post", "is this ready to publish", "critique this draft" |
| Showing instead of telling: find where the reader must picture or simulate something unaided, brainstorm candidate figures, diagrams, simulations, or interactive demos, then plan or build them. Works on an outline or a draft. | [subskills/visual-explainer/SKILL.md](subskills/visual-explainer/SKILL.md) | "what could I visualize here", "brainstorm figures for this draft", "make this explanation interactive", "build a demo for this section" |
| Publish-hardening: frontmatter normalization, MD/MDX safety fixes, structural scaffolding, asset hygiene. Preserves the author's voice and meaning. | [subskills/formatter/SKILL.md](subskills/formatter/SKILL.md) | "format this for the blog", "fix the frontmatter", "make this build/render" |

## Routing rules

- **Judgment vs. mechanics**: "is the writing good / ready" → editor;
  "make it build / conform" → formatter. A full publish pass runs editor
  first, then formatter — as two sequential subskill loads, not one merged
  pass.
- **Prose vs. picture**: "what should this post show", or any ask for a
  figure, diagram, simulation, or demo → visual-explainer. It runs best
  before the editor, ideally on the outline, because figures chosen early
  reshape the prose around them. The editor's visual-pacing step only flags
  gaps; the deep pass is a separate visual-explainer load.
- **Offer it unprompted**: when a post explains a mechanism, algorithm,
  system, or trade-off and nobody asked about visuals, say in one line that a
  visual-explainer pass is available. Building candidate figures is cheap
  for an agent and rarely occurs to an author mid-draft.
- **Fallback**: writing a post from scratch or non-blog documentation fits
  no row — draft with general writing guidance, then return here for
  visuals, review, and hardening.

## Discover subskills

The routing table above is the primary index. Verify frontmatter only if the
table seems stale:

```bash
PKG="$(dirname "<absolute-path-to-this-SKILL.md>")"
rg -n "^name:|^description:" "$PKG"/subskills/*/SKILL.md
```
