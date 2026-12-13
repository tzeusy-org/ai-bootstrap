---
name: excalidraw-diagram
description: >
  Use to draw flowcharts, architecture, process or sequence diagrams,
  convert Mermaid to editable Excalidraw or back, check a scene, export
  PNG or SVG, or embed an editable diagram in an existing HTML site.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5
  status: active
  last_reviewed: "2026-12-14"
compatibility: Python 3.11+ and uv. Mermaid import and image export use Playwright Chromium. Keep the sibling viz assets with this package.
---

# Excalidraw diagrams

Choose the source the reader will maintain. Use the existing file directly.
For a new workflow, write compact Mermaid from verified behavior. Spend
judgment on the relationships, decision labels and failure paths. Let the
scripts produce coordinates, bindings, IDs, colors and exports.

## Pick the deliverable

Run from this package or use absolute script and input paths.

| Request | Action |
|---|---|
| “Convert this flowchart” or “draw this workflow” | [Import Mermaid](scripts/mermaid_to_excalidraw.py). Add `--svg` for a static companion and `--html` for an editable one. |
| “Put this diagram on our site so readers can edit it” | [Embed a portable editor](references/embedding.md). Readers download their changes. |
| “Show this plan as a page and save my edits back to disk” | Use [viz](../viz/SKILL.md) and its native Excalidraw block. |
| “Render this scene” or “check the layout” | [Check or render](scripts/render_excalidraw.py) the existing file. |
| “Give me Mermaid from this drawing” | [Export a flowchart](scripts/excalidraw_to_mermaid.py). Review any omitted connections. |

```bash
uv run scripts/render_excalidraw.py --install-browser   # once if Chromium is missing
uv run scripts/mermaid_to_excalidraw.py flow.mmd --svg --html
uv run scripts/render_excalidraw.py flow.excalidraw --check
uv run scripts/render_excalidraw.py flow.excalidraw -f html -o flow.html
uv run scripts/excalidraw_to_mermaid.py flow.excalidraw -o extracted.mmd
```

The commands print paths. Keep large JSON and HTML out of the model
context. Existing outputs must be identical or the command stops. After
a reader edits a scene, use that file or generate a new version beside it.
Reserve `--force` for deliberate replacement of known derived files.

## Compose and verify

- Use [recipes and sizing formulas](references/design-patterns.md) for a
  decision, retry loop, fan-out, architecture boundary or request trace.
  For an overview show the main change. For technical detail include
  actual components, messages and failure behavior. Split unrelated flows.
- Use [Mermaid interoperability](references/mermaid-interoperability.md)
  for Markdown blocks, unsupported inputs and lossy reverse conversion.
  An image-only fallback cannot satisfy an editable-diagram request.
- The [theme catalog](references/theme-catalog.md) defaults to dark.
  Pick `--theme vscode-light` for a light document. Preserve authored
  palettes when editing.
- When spatial placement carries meaning, use the editor or consult
  [native scene fields](references/json-schema.md) and
  [element templates](references/element-templates.md) for precise edits.
- Follow the [render checklist](references/render-checklist.md). Confirm
  relationships and inspect the actual target size. For edits, test a
  change and reopen the saved result. Report remaining loss or warnings.
