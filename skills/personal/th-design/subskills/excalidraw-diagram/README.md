# Excalidraw diagrams

A maintained fork of [coleam00/excalidraw-diagram-skill](https://github.com/coleam00/excalidraw-diagram-skill)
under [th-design](../../SKILL.md). This package produces native diagrams,
portable HTML editors and static previews. Its [skill](SKILL.md) selects
the workflow. Keep the sibling `viz` directory when installing it.

## From Mermaid to a deliverable

Run from this directory with Python 3.11+ and uv. The `uv run` scripts
declare their dependencies. Install the matching Chromium once or set
`PLAYWRIGHT_CHROMIUM` to a compatible local executable.

```bash
uv run scripts/render_excalidraw.py --install-browser
uv run scripts/mermaid_to_excalidraw.py tests/fixtures/skill-workflow.mmd -o example.excalidraw --svg --html --title "Diagram workflow"
uv run scripts/render_excalidraw.py example.excalidraw --check
```

Open `example.html` in a current browser. Try changing the question,
then download the edited scene or another editable HTML file. Static
sites can [embed the editor](references/embedding.md) with an iframe.
For edits that must be written to a file on the server, use
[viz](../viz/SKILL.md). No LLM, npm install, CDN or server is involved in
converting a file after setup. Use `uv run --offline` with a warm cache.

## Existing scenes

```bash
uv run scripts/render_excalidraw.py example.excalidraw -f html -o edit.html
uv run scripts/render_excalidraw.py example.excalidraw -f svg --theme midnight
uv run scripts/render_excalidraw.py example.excalidraw -f png --scale 2
uv run scripts/excalidraw_to_mermaid.py example.excalidraw -o extracted.mmd
```

Use the [theme catalog](references/theme-catalog.md) for named palettes.
The default theme for new scenes is dark. A render preserves the authored
background unless you request another theme. Specify `-o` to choose a
filename. Otherwise the renderer adds a suffix for a non-default theme.

A different existing output needs a new path or deliberate `--force`.
Do not point a reverse conversion at the original Mermaid source. Review
[conversion limits](references/mermaid-interoperability.md) and verify
labels and endpoints, especially after manual rearrangement.

## Maintenance

- The [viz browser bundles](../viz/assets/vendor/versions.json) supply the
  editor, font assets, Mermaid importer and SVG exporter. One pinned
  [npm recipe](../viz/scripts/refresh_vendor.sh) rebuilds both workflows.
  For an authorized refresh run `bash scripts/refresh.sh` from the
  repository root. Check the generated files and version metadata together.
- Run `bash tests/regenerate.sh` to rebuild the [native example](tests/output/skill-workflow.excalidraw),
  reverse export and [default](tests/output/skill-workflow-default.svg)
  and [midnight](tests/output/skill-workflow-midnight.svg) previews from
  [the Mermaid source](tests/fixtures/skill-workflow.mmd). Inspect the
  result before accepting a fixture change. Generated HTML stays local.
- Exercise the CLI, renderer, static iframe, both downloads and the
  file-backed editor. Browser tests require a working Chromium.

```bash
uv run --with pytest --with playwright==1.65.3 python -m pytest -q -rs tests ../viz/tests
```
