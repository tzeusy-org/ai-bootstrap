#!/usr/bin/env bash
# One npm recipe supplies Mermaid, the editor, fonts and exportToSvg for both design workflows.
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
exec bash "$ROOT/skills/personal/th-design/subskills/viz/scripts/refresh_vendor.sh" "$@"
