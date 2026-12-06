#!/usr/bin/env bash
# Antigravity CLI (agy) SessionStart hook: inject `bd prime` as a system message,
# mirroring Claude's SessionStart hook. Outside a beads repo it injects nothing.
# agy runs hooks from $HOME, so resolve the workspace from the hook input.
set -uo pipefail
input="$(cat)"
workspace="$(jq -r '.workspacePaths[0] // .cwd // empty' <<<"$input" 2>/dev/null)"
if [ -z "$workspace" ] || ! cd -- "$workspace" 2>/dev/null; then
    printf '{}\n'
    exit 0
fi
context="$(bd prime 2>/dev/null)" || context=""
if [ -z "$context" ]; then
    printf '{}\n'
    exit 0
fi
jq -n --arg m "$context" '{injectSteps: [{systemMessage: {systemMessage: $m}}]}'
