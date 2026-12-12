#!/usr/bin/env bash
# Usage: bash harness_doctor.sh. Static checks only. No startup files or refresh.
set -uo pipefail
dotfiles=${DOTFILES_DIR:-"$HOME/.dotfiles"}
bootstrap="$dotfiles/ai-bootstrap"
fails=0

check() {
    local label=$1
    shift
    if "$@" >/dev/null 2>&1; then
        printf 'PASS  %s\n' "$label"
    else
        printf 'FAIL  %s (status %d)\n' "$label" "$?"
        fails=$((fails + 1))
    fi
}

check_catalog() {
    python3 - "$1" <<'PY'
import pathlib, sys
root = pathlib.Path(sys.argv[1])
entries = [item for item in root.iterdir() if not item.name.startswith(".")]
if not entries:
    sys.exit(1)
for entry in entries:
    if not (entry / "SKILL.md").is_file():
        sys.exit(1)
    if root.parent.name == ".codex":
        if entry.is_symlink() or (entry / "SKILL.md").is_symlink():
            sys.exit(1)
        if any(child.is_dir() for child in entry.iterdir()):
            sys.exit(1)
PY
}

check_submodules() {
    local output
    output=$(GIT_TERMINAL_PROMPT=0 git -C "$1" submodule status --recursive) || return $?
    while IFS= read -r row; do
        [[ -z $row || $row == " "* ]] || return 1
    done <<< "$output"
}

for bin in uv rg gh jq git python3; do
    check "binary $bin" command -v "$bin"
done
for tool in .claude .gemini .gemini/antigravity .codex; do
    check "$tool catalog entries" check_catalog "$bootstrap/$tool/skills"
done
check "dotfiles submodules" check_submodules "$dotfiles"
check "ai-bootstrap submodules" check_submodules "$bootstrap"
printf 'Static checks failed: %d\n' "$fails"
exit "$((fails > 0))"
