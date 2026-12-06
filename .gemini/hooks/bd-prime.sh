#!/usr/bin/env bash
# Antigravity CLI (agy) SessionStart hook: inject `bd prime` as a system message,
# mirroring Claude's SessionStart hook. Outside a beads repo it injects nothing.
set -uo pipefail
cat >/dev/null  # hook input JSON on stdin; unused
context="$(bd prime 2>/dev/null)" || context=""
if [ -z "$context" ]; then
    printf '{}\n'
    exit 0
fi
jq -n --arg m "$context" '{injectSteps: [{systemMessage: {systemMessage: $m}}]}'
