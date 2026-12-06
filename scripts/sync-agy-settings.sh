#!/usr/bin/env bash

# Merge the tracked Antigravity CLI (agy) settings into its live settings file.
#
# agy rewrites ~/.gemini/antigravity-cli/settings.json on every start (mode 0600,
# non-default values only) and stores sign-in state there, so the file cannot be
# a symlink. Tracked keys win; permission rule arrays are unioned so rules added
# through /permissions survive. Prints "changed" or "unchanged".
set -euo pipefail

root="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd -P)"
desired="${1:-$root/.gemini/agy-settings.json}"
live="${AGY_SETTINGS_FILE:-$HOME/.gemini/antigravity-cli/settings.json}"

jq -e 'type == "object"' "$desired" >/dev/null
mkdir -p "$(dirname "$live")"
if [ -s "$live" ]; then
    current="$(jq -e 'if type == "object" then . else error("not an object") end' "$live")"
else
    current='{}'
fi

merged="$(jq -n --argjson cur "$current" --slurpfile want "$desired" '
    $want[0] as $w
    | ($cur * ($w | del(.permissions)))
    | reduce (($w.permissions // {}) | keys[]) as $k (.;
        .permissions[$k] = (((.permissions[$k] // []) + $w.permissions[$k]) | unique))
')"

if [ "$merged" = "$(jq . <<<"$current")" ]; then
    echo unchanged
    exit 0
fi
temporary="$(mktemp "$(dirname "$live")/.settings.XXXXXX")"
trap 'rm -f -- "$temporary"' EXIT
printf '%s\n' "$merged" > "$temporary"
chmod 600 "$temporary"
mv -f -- "$temporary" "$live"
trap - EXIT
echo changed
