#!/usr/bin/env bash
# Only the checked-in example is regenerated. The authored source is the Mermaid file.
set -euo pipefail
cd "$(dirname "${BASH_SOURCE[0]}")/.."
base=tests/output/skill-workflow
uv run scripts/mermaid_to_excalidraw.py tests/fixtures/skill-workflow.mmd -o "$base.excalidraw" --force
uv run scripts/render_excalidraw.py "$base.excalidraw" --check
uv run scripts/excalidraw_to_mermaid.py "$base.excalidraw" --force
for theme in default midnight; do
    uv run scripts/render_excalidraw.py "$base.excalidraw" -f svg --theme "$theme" -o "$base-$theme.svg" --force
done
