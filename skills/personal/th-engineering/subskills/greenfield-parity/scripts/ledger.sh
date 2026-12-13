#!/usr/bin/env bash
# Emit the already-known ledger for an idempotent audit run: open/in-progress
# beads, recently closed beads, prior review packets, and the last recorded
# convergence record. The lead projects only relevant IDs for reviewers.
#
# Usage: ledger.sh [repo_root] [closed_limit] [packet_repo]
#   repo_root     Beads-backed repo (default: cwd)
#   closed_limit  how many recently closed beads to list (default: 40)
#   packet_repo   project name used for questionnaires (default: root basename)
set -euo pipefail
root="${1:-.}"; limit="${2:-40}"
command -v bd >/dev/null || { echo "ledger.sh: bd CLI not found; cannot build ledger" >&2; exit 2; }
command -v jq >/dev/null || { echo "ledger.sh: jq not found" >&2; exit 2; }
cd -- "$root"
repo="${3:-$(basename "$(pwd -P)")}"
[[ "$repo" != */* ]] || { echo "Invalid packet repository name" >&2; exit 2; }
[[ "$limit" =~ ^(0|[1-9][0-9]*)$ ]] || { echo "Invalid closed limit" >&2; exit 2; }
# One snapshot. Keys from older closed work still count for reconciliation.
bd list --all --limit 0 --json | jq -esr --argjson limit "$limit" '
  if length != 1 or (.[0] | type) != "array" then error("expected a Beads list") else .[0] end
  | def nonblank: type == "string" and test("\\S");
    if all(.[]; (.id | nonblank) and (.status | nonblank) and (.title | nonblank)
                and (.design == null or (.design | type) == "string"))
    then . else error("incomplete Beads rows") end
  | "## Open / in-progress",
    (.[] | select(.status != "closed") | [.id, .status, ((.labels // []) | join(",")), .title] | @tsv),
    "## Recently closed (last \($limit))",
    (map(select(.status == "closed")) | sort_by(.closed_at) | reverse
      | (if $limit == 0 then . else .[:$limit] end)[] | [.id, .closed_at, .title] | @tsv),
    "## Audit-keyed beads",
    (.[] | . as $issue | (.design // "") | split("\n")[]
      | select(test("^Audit-key: greenfield:")) | [$issue.id, $issue.status, .] | @tsv)
'
# Absence is normal on a first run. An unreadable or redirected history
# cannot establish that the project has no earlier decisions.
check_directory() {
  local dir="$1" nearest="$1"
  # A failed stat can also mean a parent is not searchable.
  while [[ ! -e "$nearest" && ! -L "$nearest" ]]; do
    nearest="$(dirname -- "$nearest")"
  done
  if [[ -L "$dir" || ! -d "$nearest" || ! -x "$nearest" || ( -d "$dir" && ! -r "$dir" ) ]]; then
    printf 'ledger.sh: cannot read directory %s\n' "$dir" >&2
    exit 1
  fi
}

check_file() {
  if [[ -L "$1" || ! -f "$1" || ! -r "$1" ]]; then
    printf 'ledger.sh: expected a readable regular file at %s\n' "$1" >&2
    exit 1
  fi
}

echo; echo "## Prior review packets"
shopt -s nullglob
check_directory docs
check_directory docs/reviews
reviews=(docs/reviews/*)
last=""
for review in "${reviews[@]}"; do
  printf '%s\n' "${review##*/}"
  if [[ "$review" == *greenfield-delta.md ]]; then
    last="$review"  # Dated filenames sort chronologically.
  fi
done
(( ${#reviews[@]} )) || echo "(none)"
echo; echo "## Last convergence record"
if [[ -n "$last" ]]; then
  check_file "$last"
  grep -E '^(Audited|Findings|Parity share|Owner gates):' "$last"
else
  echo "(none — first run)"
fi

# Mirror questionnaire_web.state_dir_for. Only submitted snapshots are
# stable: the top-level fields remain editable, even after completion.
summarize_packet() {
  local packet="$1" abs stem digest state answers hash
  check_file "$packet"
  abs="$(realpath -- "$packet")"
  stem="$(basename "$abs" .md)"
  digest="$(printf '%s' "$abs" | sha1sum | cut -c1-8)"
  state="$qroot/$stem-$digest"
  check_directory "$state"
  answers="$state/answers.json"
  if [[ ! -e "$answers" && ! -L "$answers" ]]; then
    printf '  %s: no answers recorded\n' "${packet##*/}"
    return
  fi
  check_file "$answers"
  hash="$(sha256sum < "$packet")"
  jq -esr --arg p "${packet##*/}" --arg path "$abs" --arg hash "${hash%% *}" '
    if length != 1 then error("expected one answer record") else .[0] end
    | if (.items | type) != "object" or
         (has("submissions") and (.submissions | type) != "array")
      then error("invalid answer record") end
    | .submissions[-1] as $last
    | if .completed_at == null and (.submissions | length) == 0 then
        "  \($p): no submission"
      elif (has("submissions") | not) then
        "  \($p): legacy record, confirm decision before use"
      elif .packet != $path or .packet_sha256 != $hash then
        "  \($p): stale packet, recheck before use"
      elif (.completed_at | type != "string" or length == 0)
           or $last.at != .completed_at or $last.seq != (.submissions | length)
           or ($last.items | type != "object" or length == 0)
           or any($last.items[]; type != "object")
           or ($last.apply_now | type != "boolean") then
        error("incomplete submission")
      else
        "  \($p): completed: \(.completed_at) apply_now: \($last.apply_now) answered: \($last.items | length)"
      end
  ' "$answers"
}

echo; echo "## Prior owner questionnaires (packets + answers)"
qroot="${QUESTIONNAIRE_STATE_ROOT:-$HOME/.tmp/user-questionnaire}"
check_directory "$qroot"
found=0
for dir in "$qroot/$repo-"[0-9][0-9][0-9][0-9]-[0-9][0-9]-[0-9][0-9]-greenfield; do
  check_directory "$dir"
  found=1
  printf '%s\n' "$dir"
  for packet in "$dir"/*.md; do
    summarize_packet "$packet"
  done
done
(( found )) || echo "(none)"
