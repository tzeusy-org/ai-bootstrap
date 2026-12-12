#!/usr/bin/env bash
# shape-scan.sh — Discover and assess project shape artifacts
# Usage: shape-scan.sh [--telemetry] [project-root]
#
# Detects the about/ canon (heart-and-soul, legends-and-lore, lay-and-land,
# craft-and-care), the optional .syzygy canon (governance/{doctrine,contracts,
# policies} and map/; one pillar, one home), openspec/ at root, and legacy
# layouts (docs/rfcs/, maps/, ...). Spec: references/maturity-rubric.md.
# Pass --telemetry to also query external/network tracker state (bd open epics,
# gh stale open PRs); local git telemetry always runs at a git repo top-level.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
LOCAL_SKILL_VALIDATOR="$SCRIPT_DIR/validate_local_skill.py"
TELEMETRY=0
ROOT="."
for arg in "$@"; do
  case "$arg" in
    --telemetry) TELEMETRY=1 ;;
    -h|--help)
      echo "Usage: shape-scan.sh [--telemetry] [project-root]"
      exit 0
      ;;
    -*)
      echo "Unknown option: $arg" >&2
      exit 2
      ;;
    *)
      ROOT="$arg"
      ;;
  esac
done
ROOT="$(cd "$ROOT" && pwd -P)"
active_change_count=0
valid_skill_names=""
template_skill_names=""
# Canonical navigation layout: one `doctrine` superskill whose subskills/ hold
# the five pillar navigators. Legacy layout: five top-level pillar skills.
DOCTRINE_SKILL="doctrine"
superskill_pillar_names=""
legacy_pillar_names=""
doctrine_router_valid=0

echo "=== Project Shape Scan ==="
echo "Root: $ROOT"
echo ""

# --- Helpers ---
check_dir() {
  local label="$1" dir="$2"
  if [ -d "$dir" ]; then
    local count
    count=$(find "$dir" -name '*.md' -type f 2>/dev/null | wc -l)
    echo "  [FOUND] $label ($count markdown files)"
    return 0
  else
    echo "  [ABSENT] $label"
    return 1
  fi
}

check_file() {
  local label="$1" file="$2"
  if [ -f "$file" ]; then
    local lines
    lines=$(wc -l < "$file")
    echo "    - $label ($lines lines)"
    return 0
  else
    return 1
  fi
}

is_placeholder_file() {
  local file="$1"
  [ -f "$file" ] || return 1
  if grep -Eq 'SHAPE-SCAFFOLD|\[domain\]|\[summary\]|\[Contract from RFCs\]|\[Boundary from topology\]|\[Rule from doctrine\]|One paragraph thesis statement|Add rows for|Replace this scaffold|placeholder/template content' "$file"; then
    return 0
  fi
  if grep -Eq '^#{1,6}.*<Title>|^\*\*Author:\*\*[[:space:]]*<name>[[:space:]]*$|^name:[[:space:]]*<name>[[:space:]]*$' "$file"; then
    return 0
  fi
  if grep -Eq '^[[:space:]]*[0-9]+\.$|^[[:space:]]*-$|^\|[[:space:]]*\|([[:space:]]*\|)+$' "$file"; then
    return 0
  fi
  return 1
}

count_authored_markdown_files() {
  local dir="$1"
  local authored=0
  [ -d "$dir" ] || {
    echo 0
    return
  }
  while IFS= read -r file; do
    if ! is_placeholder_file "$file"; then
      authored=$((authored + 1))
    fi
  done < <(find "$dir" -name '*.md' -type f 2>/dev/null | sort)
  echo "$authored"
}

count_numbered_doctrine_items() {
  local file="$1"
  [ -f "$file" ] || {
    echo 0
    return
  }
  awk '
    BEGIN {
      in_rules = 0
      rules_level = 0
      count = 0
    }
    {
      if (match($0, /^#+[[:space:]]+/)) {
        prefix_length = RLENGTH
        heading_marker = $0
        sub(/[[:space:]].*$/, "", heading_marker)
        level = length(heading_marker)
        title = substr($0, prefix_length + 1)
        gsub(/[[:space:]]+$/, "", title)

        if (level <= 6 && tolower(title) ~ /^non-negotiable (rules|principles)$/) {
          in_rules = 1
          rules_level = level
          next
        }

        if (in_rules && level <= rules_level) {
          in_rules = 0
        }

        if (in_rules && level <= 6 && $0 ~ /^#+[[:space:]]+[0-9]+\.[[:space:]]+[^[:space:]]/) {
          count++
        }
        next
      }

      if (in_rules && $0 ~ /^[[:space:]]*[0-9]+\.[[:space:]]+[^[:space:]]/) {
        count++
      }
    }
    END { print count }
  ' "$file"
}

# Count namespaced doctrine rule definitions (`**VIS-1 — ...**` bold-paragraph
# form) across a doctrine directory; a rule cited in several files counts once.
count_doctrine_rule_ids() {
  local dir="$1"
  [ -d "$dir" ] || {
    echo 0
    return
  }
  { grep -hoE '^\*\*[A-Z]{2,6}-[0-9]+' "$dir"/*.md 2>/dev/null || true; } | sort -u | wc -l | tr -d ' '
}

count_markdown_files() {
  local dir="$1" pattern="${2:-*.md}"
  [ -d "$dir" ] || {
    echo 0
    return
  }
  find "$dir" -type f -name "$pattern" 2>/dev/null | wc -l
}

count_files_matching() {
  local dir="$1" pattern="$2" grep_pattern="$3"
  local matches=0
  [ -d "$dir" ] || {
    echo 0
    return
  }
  while IFS= read -r file; do
    grep -Eiq "$grep_pattern" "$file" && matches=$((matches + 1))
  done < <(find "$dir" -type f -name "$pattern" 2>/dev/null | sort)
  echo "$matches"
}

list_active_change_dirs() {
  local changes_dir="$1"
  [ -d "$changes_dir" ] || return 0
  find "$changes_dir" -maxdepth 1 -mindepth 1 -type d ! -name archive 2>/dev/null | sort
}

list_active_spec_files() {
  local openspec_dir="$1"
  if [ -d "$openspec_dir/specs" ]; then
    find "$openspec_dir/specs" -name 'spec.md' -type f 2>/dev/null
  fi
  while IFS= read -r change_dir; do
    [ -d "$change_dir/specs" ] || continue
    find "$change_dir/specs" -name 'spec.md' -type f 2>/dev/null
  done < <(list_active_change_dirs "$openspec_dir/changes")
}

list_active_openspec_markdown_files() {
  local openspec_dir="$1"
  [ -d "$openspec_dir" ] || return 0
  find "$openspec_dir" -name '*.md' -type f \
    ! -path "$openspec_dir/changes/archive/*" 2>/dev/null | sort
}

count_stream_paths() {
  local count=0 file
  while IFS= read -r file; do
    [ -e "$file" ] || continue
    count=$((count + 1))
  done
  echo "$count"
}

count_authored_stream_files() {
  local count=0 file
  while IFS= read -r file; do
    [ -f "$file" ] || continue
    if ! is_placeholder_file "$file"; then
      count=$((count + 1))
    fi
  done
  echo "$count"
}

count_stream_files_matching() {
  local grep_pattern="$1" matches=0 file
  while IFS= read -r file; do
    [ -f "$file" ] || continue
    grep -Eiq "$grep_pattern" "$file" && matches=$((matches + 1))
  done
  echo "$matches"
}

count_paths_matching() {
  local grep_pattern="$1"
  shift
  local matches=0
  local path
  for path in "$@"; do
    [ -f "$path" ] || continue
    grep -Eiq "$grep_pattern" "$path" && matches=$((matches + 1))
  done
  echo "$matches"
}

classify_content_state() {
  local authored="$1" total="$2"
  if [ "$total" -eq 0 ]; then
    echo "empty"
  elif [ "$authored" -eq 0 ]; then
    echo "scaffolded"
  elif [ "$authored" -lt "$total" ]; then
    echo "mixed"
  else
    echo "authored"
  fi
}

emit_content_state() {
  local label="$1" state="$2"
  case "$state" in
    empty) echo "  Content: EMPTY — structure exists but no markdown content yet" ;;
    scaffolded) echo "  Content: SCAFFOLDED — placeholder/template content still present" ;;
    mixed) echo "  Content: MIXED — some authored content, some scaffold/template content remains" ;;
    authored) echo "  Content: AUTHORED — no scaffold markers detected in markdown files" ;;
    *) echo "  Content: UNKNOWN" ;;
  esac
}

mark_skill_name() {
  local name="$1" variable_name="$2" current_value
  current_value="${!variable_name}"
  case " $current_value " in
    *" $name "*) return ;;
  esac
  printf -v "$variable_name" '%s%s ' "$current_value" "$name"
}

# Validate one SKILL.md against the expected skill name.
# Echoes a status token: VALID | TEMPLATE | INVALID:<detail> | UNVERIFIED:<detail>
validate_skill_file() {
  local skill_path="$1" expected_name="$2"
  local validation_output validation_status=0
  if ! command -v uv >/dev/null 2>&1; then
    echo "UNVERIFIED:YAML validator unavailable: uv is required"
    return
  fi
  if [ ! -f "$LOCAL_SKILL_VALIDATOR" ]; then
    echo "UNVERIFIED:YAML validator unavailable: $LOCAL_SKILL_VALIDATOR is missing"
    return
  fi
  validation_output=$(uv run --quiet --script "$LOCAL_SKILL_VALIDATOR" "$skill_path" "$expected_name" 2>&1) || validation_status=$?
  if [ "$validation_status" -ne 0 ]; then
    validation_output=$(printf '%s' "$validation_output" | tr '\n' ' ')
    if [ "$validation_status" -eq 1 ] && [[ "$validation_output" == invalid\ skill\ frontmatter:* ]]; then
      echo "INVALID:${validation_output#invalid skill frontmatter: }"
    else
      echo "UNVERIFIED:YAML validator unavailable (exit $validation_status): $validation_output"
    fi
    return
  fi
  if is_placeholder_file "$skill_path"; then
    echo "TEMPLATE"
  else
    echo "VALID"
  fi
}

# A pillar navigator may live in either layout. Canonical wins when both exist.
#   canonical: <tool>/skills/doctrine/subskills/<name>/SKILL.md
#   legacy:    <tool>/skills/<name>/SKILL.md
check_skill() {
  local name="$1"
  local found=0
  for tool_dir in .claude .codex .gemini .opencode; do
    local layout skill_path label status
    for layout in superskill legacy; do
      if [ "$layout" = superskill ]; then
        skill_path="$ROOT/$tool_dir/skills/$DOCTRINE_SKILL/subskills/$name/SKILL.md"
        label="$tool_dir/skills/$DOCTRINE_SKILL/subskills/$name/"
      else
        skill_path="$ROOT/$tool_dir/skills/$name/SKILL.md"
        label="$tool_dir/skills/$name/"
      fi
      [ -f "$skill_path" ] || continue
      found=1
      status="$(validate_skill_file "$skill_path" "$name")"
      case "$status" in
        VALID)
          if [ "$layout" = superskill ]; then
            echo "    - $label [VALID]"
            mark_skill_name "$name" superskill_pillar_names
          else
            echo "    - $label [VALID, LEGACY LAYOUT] move under skills/$DOCTRINE_SKILL/subskills/"
            mark_skill_name "$name" legacy_pillar_names
          fi
          mark_skill_name "$name" valid_skill_names
          ;;
        TEMPLATE)
          if [ "$layout" = superskill ]; then
            echo "    - $label [VALID, TEMPLATE] customize before relying on agent navigation"
            mark_skill_name "$name" superskill_pillar_names
          else
            echo "    - $label [VALID, TEMPLATE, LEGACY LAYOUT] customize and move under skills/$DOCTRINE_SKILL/subskills/"
            mark_skill_name "$name" legacy_pillar_names
          fi
          mark_skill_name "$name" template_skill_names
          mark_skill_name "$name" valid_skill_names
          ;;
        INVALID:*) echo "    - $label [INVALID] ${status#INVALID:}" ;;
        *) echo "    - $label [UNVERIFIED] ${status#UNVERIFIED:}" ;;
      esac
    done
  done
  if [ "$found" -eq 0 ]; then
    echo "    - No local skill installed for '$name'"
  fi
}

# The router itself: one skill entry in the agent's global catalog, whose body
# must link every pillar subskill it ships.
check_doctrine_router() {
  local found=0
  for tool_dir in .claude .codex .gemini .opencode; do
    local router_path="$ROOT/$tool_dir/skills/$DOCTRINE_SKILL/SKILL.md"
    [ -f "$router_path" ] || continue
    found=1
    local status unlinked=""
    status="$(validate_skill_file "$router_path" "$DOCTRINE_SKILL")"
    case "$status" in
      VALID|TEMPLATE)
        local pillar
        for pillar in $superskill_pillar_names; do
          grep -Fq "subskills/$pillar/SKILL.md" "$router_path" || unlinked="$unlinked$pillar "
        done
        if [ -n "$unlinked" ]; then
          echo "  - $tool_dir/skills/$DOCTRINE_SKILL/ [INCOMPLETE ROUTER] routing table missing: ${unlinked% }"
        elif [ "$status" = TEMPLATE ]; then
          echo "  - $tool_dir/skills/$DOCTRINE_SKILL/ [VALID, TEMPLATE] customize the routing table before relying on it"
          doctrine_router_valid=1
        else
          echo "  - $tool_dir/skills/$DOCTRINE_SKILL/ [VALID]"
          doctrine_router_valid=1
        fi
        ;;
      INVALID:*) echo "  - $tool_dir/skills/$DOCTRINE_SKILL/ [INVALID] ${status#INVALID:}" ;;
      *) echo "  - $tool_dir/skills/$DOCTRINE_SKILL/ [UNVERIFIED] ${status#UNVERIFIED:}" ;;
    esac
  done
  if [ "$found" -eq 0 ]; then
    echo "  - No doctrine superskill router installed"
  fi
}

# Resolve pillar directory: first existing candidate wins (canonical about/,
# then the optional .syzygy canon, then legacy fallbacks)
resolve_pillar() {
  local candidate
  for candidate in "$@"; do
    if [ -d "$candidate" ]; then
      echo "$candidate"
      return
    fi
  done
  echo ""
}

# Warn when the same pillar exists in both the about/ and .syzygy canons —
# dual homes for one pillar are a duplicate-truth smell in either canon.
warn_dual_canon() {
  local about_dir="$1" syzygy_dir="$2"
  if [ -d "$about_dir" ] && [ -d "$syzygy_dir" ]; then
    echo "    [DUAL-CANON] Both ${about_dir#$ROOT/}/ and ${syzygy_dir#$ROOT/}/ exist — one pillar must have one home; consolidate into a single canon"
  fi
}

resolve_design_contract_dir() {
  if [ -d "$ROOT/about/legends-and-lore" ]; then
    echo "$ROOT/about/legends-and-lore"
  elif [ -d "$ROOT/.syzygy/governance/contracts" ]; then
    echo "$ROOT/.syzygy/governance/contracts"
  elif [ -d "$ROOT/docs/rfcs" ] || [ -d "$ROOT/docs/adrs" ]; then
    echo "$ROOT/docs"
  elif [ -d "$ROOT/rfcs" ]; then
    echo "$ROOT/rfcs"
  elif [ -d "$ROOT/adrs" ]; then
    echo "$ROOT/adrs"
  elif [ -d "$ROOT/design" ]; then
    echo "$ROOT/design"
  elif [ -d "$ROOT/decisions" ]; then
    echo "$ROOT/decisions"
  else
    echo ""
  fi
}

resolve_topology_dir() {
  resolve_pillar "$ROOT/about/lay-and-land" "$ROOT/.syzygy/map" "$ROOT/maps" "$ROOT/architecture" "$ROOT/diagrams" "$ROOT/topology"
}

resolve_standards_dir() {
  resolve_pillar "$ROOT/about/craft-and-care" "$ROOT/.syzygy/governance/policies" "$ROOT/docs/engineering" "$ROOT/docs/standards" "$ROOT/engineering" "$ROOT/standards"
}

# --- Executability and size helpers (budgets: references/maturity-rubric.md) ---
REQ_CITED_PCT_MIN=80
INSTRUCTION_LINES_MAX=300
DOC_LINES_MAX=500
DOC_FILES_FLOOR=25
GOVERNANCE_LINES_MAX=10000
ACTIVE_CHANGE_MAX=5
ACTIVE_CHANGE_MAX_DAYS=30
STALE_PR_MAX_DAYS=14
STALE_PR_MAX=3
APPARATUS_COMMIT_PCT_MAX=35
APPARATUS_COMMIT_MIN_SAMPLE=20
STALE_CHANGE_NAMES_MAX=10
GOVERNANCE_RE='^(about|\.syzygy|openspec|docs)/'
TEST_TOOLING_RE='^(scripts|migrations|spec)/|(^|/)(tests?|__tests__|e2e|fixtures?|testdata|__fixtures__|__snapshots__|alembic/versions)/|(_test\.[^/]+|_spec\.[^/]+|\.test\.[^/]+|\.spec\.[^/]+|(^|/)test_[^/]+|conftest\.py)$'

run_with_timeout() {
  local seconds="$1"
  shift
  if command -v timeout >/dev/null 2>&1; then
    timeout "$seconds" "$@"
  else
    "$@"
  fi
}

# Repo files relative to ROOT: tracked plus unignored when ROOT is in a git
# work tree, else a find that prunes dependency and build directories.
list_repo_files() {
  if git -C "$ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
    LC_ALL=C comm -23 \
      <(git -C "$ROOT" -c core.quotepath=false ls-files --cached --others --exclude-standard | LC_ALL=C sort -u) \
      <(git -C "$ROOT" -c core.quotepath=false ls-files --deleted | LC_ALL=C sort -u)
  else
    (cd "$ROOT" && find . -type f | sed 's|^\./||' |
      grep -Ev '(^|/)(\.git|node_modules|\.venv|venv|target|dist|build|\.worktrees|__pycache__)/' || true)
  fi
}

# One line per active v1 requirement: its ID, or "-" when it has none. Skips
# v1-reserved/post-v1 scopes and REMOVED/RENAMED delta sections.
list_mandatory_requirements() {
  local file
  while IFS= read -r file; do
    awk '
      { sub(/\r$/, "") }
      function flush() { if (inreq && !dropped && scope !~ /post-v1|v1-reserved/) print (id == "" ? "-" : id) }
      /^###? Requirement(:|[[:space:]]*$)/ { flush(); inreq = 1; id = ""; scope = ""; next }
      /^## / { flush(); inreq = 0; dropped = ($0 ~ /REMOVED|RENAMED/) }
      inreq && /^ID:[[:space:]]/ { id = $2 }
      inreq && /^Scope:[[:space:]]/ { scope = $2 }
      END { flush() }
    ' "$file"
  done < <(list_active_spec_files "$ROOT/openspec")
}

emit_traceability_summary() {
  local doctrine_rules="$1" rfc_docs="$2" rfc_doctrine_refs="$3" spec_docs="$4" spec_source_refs="$5" spec_scenarios="$6" topology_docs="$7" topology_cross_refs="$8" standards_docs="$9" standards_cross_refs="${10}"
  echo "## Traceability"
  echo "  Doctrine rules detected: $doctrine_rules"
  echo "  Design contracts referencing doctrine: $rfc_doctrine_refs/$rfc_docs"
  echo "  Specs with source references: $spec_source_refs/$spec_docs"
  echo "  Specs with scenarios: $spec_scenarios/$spec_docs"
  echo "  Topology docs cross-linking other pillars: $topology_cross_refs/$topology_docs"
  echo "  Standards docs cross-linking other pillars: $standards_cross_refs/$standards_docs"
}

# --- Pillar 1: Doctrine ---
echo "## Pillar 1: Doctrine (WHY)"
HAS_DIR=$(resolve_pillar "$ROOT/about/heart-and-soul" "$ROOT/.syzygy/governance/doctrine" "$ROOT/heart-and-soul")
if [ -n "$HAS_DIR" ]; then
  label="${HAS_DIR#$ROOT/}"
  total_md=$(find "$HAS_DIR" -name '*.md' -type f 2>/dev/null | wc -l)
  authored_md=$(count_authored_markdown_files "$HAS_DIR")
  doctrine_state=$(classify_content_state "$authored_md" "$total_md")
  check_dir "$label/" "$HAS_DIR"
  emit_content_state "Doctrine" "$doctrine_state"
  [ "$HAS_DIR" = "$ROOT/heart-and-soul" ] && echo "    [LEGACY] Consider moving to about/heart-and-soul/"
  [ "$HAS_DIR" = "$ROOT/.syzygy/governance/doctrine" ] && echo "    [SYZYGY-CANON] Doctrine maintained under .syzygy/governance/doctrine/"
  warn_dual_canon "$ROOT/about/heart-and-soul" "$ROOT/.syzygy/governance/doctrine"
  check_file "vision.md" "$HAS_DIR/vision.md" || echo "    - [MISSING] vision.md (critical)"
  for f in v1 architecture trust-and-evidence security failure development validation README; do
    check_file "$f.md" "$HAS_DIR/$f.md" || true
  done
  echo "  Local skill:"
  check_skill "heart-and-soul"
  # Adjacent decisions layer (owner decision records): visibility only, never a pillar.
  DEC_DIR=""
  [ -d "$ROOT/.syzygy/governance/decisions" ] && DEC_DIR="$ROOT/.syzygy/governance/decisions"
  [ -z "$DEC_DIR" ] && [ -d "$ROOT/about/heart-and-soul/decisions" ] && DEC_DIR="$ROOT/about/heart-and-soul/decisions"
  if [ -n "$DEC_DIR" ]; then
    dec_docs=$(count_markdown_files "$DEC_DIR")
    echo "  Decisions layer: [FOUND] ${DEC_DIR#$ROOT/}/ ($dec_docs markdown files)"
  else
    echo "  Decisions layer: [ABSENT] — no .syzygy/governance/decisions/ or about/heart-and-soul/decisions/"
  fi
else
  echo "  [ABSENT] about/heart-and-soul/"
  for f in PHILOSOPHY.md MANIFESTO.md VALUES.md VISION.md; do
    [ -f "$ROOT/$f" ] && echo "  [HINT] Found $f in root — consider moving to about/heart-and-soul/"
  done
fi
echo ""

# --- Pillar 2: Design Contracts ---
echo "## Pillar 2: Design Contracts (HOW)"
LAL_DIR=$(resolve_design_contract_dir)
if [ -n "$LAL_DIR" ]; then
  label="${LAL_DIR#$ROOT/}"
  total_md=$(find "$LAL_DIR" -name '*.md' -type f 2>/dev/null | wc -l)
  authored_md=$(count_authored_markdown_files "$LAL_DIR")
  law_state=$(classify_content_state "$authored_md" "$total_md")
  check_dir "$label/" "$LAL_DIR"
  emit_content_state "Design Contracts" "$law_state"
  [ "$LAL_DIR" = "$ROOT/.syzygy/governance/contracts" ] && echo "    [SYZYGY-CANON] Design contracts maintained under .syzygy/governance/contracts/"
  warn_dual_canon "$ROOT/about/legends-and-lore" "$ROOT/.syzygy/governance/contracts"
  # Find rfcs — could be at about/legends-and-lore/rfcs/ or legacy docs/rfcs/
  RFC_DIR=""
  [ -d "$LAL_DIR/rfcs" ] && RFC_DIR="$LAL_DIR/rfcs"
  [ -z "$RFC_DIR" ] && [ -d "$LAL_DIR/adrs" ] && RFC_DIR="$LAL_DIR/adrs"
  if [ -n "$RFC_DIR" ]; then
    rfc_count=$(find "$RFC_DIR" -maxdepth 1 -name '*.md' -type f 2>/dev/null | wc -l)
    authored_rfc_count=$(count_authored_markdown_files "$RFC_DIR")
    echo "    - Contracts: $rfc_count documents in ${RFC_DIR#$ROOT/}/ ($authored_rfc_count authored)"
  else
    echo "    - [MISSING] rfcs/ or adrs/ (no numbered design docs)"
  fi
  REVIEW_DIR=""
  [ -d "$LAL_DIR/reviews" ] && REVIEW_DIR="$LAL_DIR/reviews"
  if [ -n "$REVIEW_DIR" ]; then
    review_count=$(find "$REVIEW_DIR" -name '*.md' -type f 2>/dev/null | wc -l)
    echo "    - Reviews: $review_count review documents"
  fi
  [ -d "$LAL_DIR/prompts" ] && echo "    - Epic prompts: present"
  [ -d "$LAL_DIR/notes" ] && echo "    - Notes: present"
  [ "$LAL_DIR" = "$ROOT/docs" ] && echo "    [LEGACY] Consider restructuring as about/legends-and-lore/"
  echo "  Local skill:"
  check_skill "legends-and-lore"
else
  echo "  [ABSENT] about/legends-and-lore/"
  if [ -d "$ROOT/docs/reviews" ]; then
    echo "  [HINT] Found docs/reviews/ without RFCs/ADRs — review notes alone do not establish the design-contract pillar"
  fi
  for d in design rfcs adrs decisions; do
    [ -d "$ROOT/$d" ] && echo "  [HINT] Found $d/ in root — consider consolidating under about/legends-and-lore/"
  done
fi
echo ""

# --- Pillar 3: Capability Specs (openspec/ — always at root) ---
echo "## Pillar 3: Capability Specs (WHAT)"
if check_dir "openspec/" "$ROOT/openspec"; then
  total_md=$(list_active_openspec_markdown_files "$ROOT/openspec" | count_stream_paths)
  authored_md=$(list_active_openspec_markdown_files "$ROOT/openspec" | count_authored_stream_files)
  spec_state=$(classify_content_state "$authored_md" "$total_md")
  substantive_specs=$(list_active_spec_files "$ROOT/openspec" | count_authored_stream_files)
  if [ -d "$ROOT/openspec/changes" ]; then
    active_change_count=$(list_active_change_dirs "$ROOT/openspec/changes" | count_stream_paths)
    echo "    - Changes: $active_change_count active spec changes"
    while IFS= read -r change_dir; do
      change_name=$(basename "$change_dir")
      if [ -d "$change_dir/specs" ]; then
        spec_count=$(find "$change_dir/specs" -name 'spec.md' -type f 2>/dev/null | wc -l)
        authored_spec_count=$(count_authored_markdown_files "$change_dir/specs")
        echo "    - $change_name: $spec_count capability specs ($authored_spec_count authored)"
      fi
    done < <(list_active_change_dirs "$ROOT/openspec/changes")
  fi
  if [ "$substantive_specs" -eq 0 ]; then
    spec_state="scaffolded"
  fi
  emit_content_state "Capability Specs" "$spec_state"
  echo "  Local skill:"
  check_skill "spec-and-spine"
else
  for d in specs requirements features; do
    [ -d "$ROOT/$d" ] && echo "  [HINT] Found $d/ in root — consider adopting openspec/"
  done
fi
echo ""

# --- Pillar 4: Topology ---
echo "## Pillar 4: Topology (WHERE)"
LAY_DIR=$(resolve_topology_dir)
if [ -n "$LAY_DIR" ]; then
  label="${LAY_DIR#$ROOT/}"
  total_md=$(find "$LAY_DIR" -name '*.md' -type f 2>/dev/null | wc -l)
  authored_md=$(count_authored_markdown_files "$LAY_DIR")
  topology_state=$(classify_content_state "$authored_md" "$total_md")
  check_dir "$label/" "$LAY_DIR"
  emit_content_state "Topology" "$topology_state"
  [ "$LAY_DIR" = "$ROOT/.syzygy/map" ] && echo "    [SYZYGY-CANON] Topology maintained under .syzygy/map/"
  warn_dual_canon "$ROOT/about/lay-and-land" "$ROOT/.syzygy/map"
  case "$label" in
    maps|architecture|diagrams|topology) echo "    [LEGACY] Consider consolidating $label/ into about/lay-and-land/" ;;
  esac
  for f in components data-flow deployment dependencies integration README; do
    check_file "$f.md" "$LAY_DIR/$f.md" || true
  done
  if [ -d "$LAY_DIR/assets" ]; then
    diagram_count=$(find "$LAY_DIR/assets" -type f 2>/dev/null | wc -l)
    echo "    - Diagrams: $diagram_count files in ${LAY_DIR#$ROOT/}/assets/"
  fi
  echo "  Local skill:"
  check_skill "lay-and-land"
else
  if [ -f "$ROOT/ARCHITECTURE.md" ]; then
    echo "  [FOUND] ARCHITECTURE.md (legacy single-file topology)"
    if is_placeholder_file "$ROOT/ARCHITECTURE.md"; then
      echo "  Content: SCAFFOLDED — placeholder/template content still present"
      topology_state="scaffolded"
    else
      echo "  Content: AUTHORED — no scaffold markers detected in markdown files"
      topology_state="authored"
    fi
    echo "    [LEGACY] Consider splitting into about/lay-and-land/"
    echo "  Local skill:"
    check_skill "lay-and-land"
  else
    echo "  [ABSENT] about/lay-and-land/"
    for d in architecture diagrams topology; do
      [ -d "$ROOT/$d" ] && echo "  [HINT] Found $d/ in root — consider consolidating under about/lay-and-land/"
    done
    topology_state="absent"
  fi
fi
echo ""

# --- Pillar 5: Engineering Standards ---
echo "## Pillar 5: Engineering Standards (WHO WE ARE WHEN WE BUILD)"
CRAFT_DIR=$(resolve_standards_dir)
if [ -n "$CRAFT_DIR" ]; then
  label="${CRAFT_DIR#$ROOT/}"
  total_md=$(find "$CRAFT_DIR" -name '*.md' -type f 2>/dev/null | wc -l)
  authored_md=$(count_authored_markdown_files "$CRAFT_DIR")
  craft_state=$(classify_content_state "$authored_md" "$total_md")
  check_dir "$label/" "$CRAFT_DIR"
  emit_content_state "Engineering Standards" "$craft_state"
  [ "$CRAFT_DIR" = "$ROOT/.syzygy/governance/policies" ] && echo "    [SYZYGY-CANON] Engineering standards maintained under .syzygy/governance/policies/"
  warn_dual_canon "$ROOT/about/craft-and-care" "$ROOT/.syzygy/governance/policies"
  case "$label" in
    docs/engineering|docs/standards|engineering|standards) echo "    [LEGACY] Consider moving to about/craft-and-care/" ;;
  esac
  for f in engineering-bar testing-and-verification observability-and-operations interfaces-and-dependencies \
    review-and-documentation security-and-secrets performance-discipline README; do
    check_file "$f.md" "$CRAFT_DIR/$f.md" || true
  done
  echo "  Local skill:"
  check_skill "craft-and-care"
else
  echo "  [ABSENT] about/craft-and-care/"
  for d in docs/engineering docs/standards engineering standards; do
    [ -d "$ROOT/$d" ] && echo "  [HINT] Found $d/ — consider consolidating under about/craft-and-care/"
  done
  craft_state="absent"
fi
echo ""

# --- Traceability ---
doctrine_rules=0
rfc_docs=0
rfc_doctrine_refs=0
spec_docs=0
spec_source_refs=0
spec_scenarios=0
topology_docs=0
topology_cross_refs=0
standards_docs=0
standards_cross_refs=0

doctrine_rules_display=""
if [ -n "${HAS_DIR:-}" ] && [ -f "$HAS_DIR/vision.md" ] && ! is_placeholder_file "$HAS_DIR/vision.md"; then
  doctrine_rules=$(count_numbered_doctrine_items "$HAS_DIR/vision.md")
  # Fall back to namespaced rule IDs (e.g. VIS-n / SEC-n across the doctrine
  # dir) before ever reporting zero: authored doctrine with an unrecognized
  # rule format must render Unknown, never a false zero.
  if [ "$doctrine_rules" -eq 0 ]; then
    doctrine_rules=$(count_doctrine_rule_ids "$HAS_DIR")
  fi
  if [ "$doctrine_rules" -eq 0 ]; then
    doctrine_rules_display="Unknown — authored doctrine present, but no numbered list/heading inside a Non-Negotiable Rules or Principles section, or namespaced (XXX-n) rule format, was recognized; do not read as zero rules"
  fi
fi

if [ -n "${LAL_DIR:-}" ]; then
  rfc_scan_dir=""
  [ -d "$LAL_DIR/rfcs" ] && rfc_scan_dir="$LAL_DIR/rfcs"
  [ -z "$rfc_scan_dir" ] && [ -d "$LAL_DIR/adrs" ] && rfc_scan_dir="$LAL_DIR/adrs"
  if [ -n "$rfc_scan_dir" ]; then
    rfc_docs=$(count_authored_markdown_files "$rfc_scan_dir")
    rfc_doctrine_refs=$(count_files_matching "$rfc_scan_dir" '*.md' 'doctrine|principle|heart-and-soul|vision\.md|non-negotiable')
  fi
fi

if [ -d "$ROOT/openspec" ]; then
  spec_docs=$(list_active_spec_files "$ROOT/openspec" | count_stream_paths)
  spec_source_refs=$(list_active_spec_files "$ROOT/openspec" | count_stream_files_matching '^Source:[[:space:]]')
  spec_scenarios=$(list_active_spec_files "$ROOT/openspec" | count_stream_files_matching '^#{3,4}[[:space:]]*Scenario:|^[[:space:]]*-[[:space:]]*\*\*WHEN\*\*')
fi

if [ -n "${LAY_DIR:-}" ] && [ -d "$LAY_DIR" ]; then
  topology_docs=$(count_authored_markdown_files "$LAY_DIR")
  topology_cross_refs=$(count_files_matching "$LAY_DIR" '*.md' 'RFC|heart-and-soul|legends-and-lore|openspec|doctrine|spec')
elif [ -f "$ROOT/ARCHITECTURE.md" ] && ! is_placeholder_file "$ROOT/ARCHITECTURE.md"; then
  topology_docs=1
  topology_cross_refs=$(count_paths_matching 'RFC|heart-and-soul|legends-and-lore|openspec|doctrine|spec' "$ROOT/ARCHITECTURE.md")
fi

if [ -n "${CRAFT_DIR:-}" ] && [ -d "$CRAFT_DIR" ]; then
  standards_docs=$(count_authored_markdown_files "$CRAFT_DIR")
  standards_cross_refs=$(count_files_matching "$CRAFT_DIR" '*.md' 'heart-and-soul|legends-and-lore|openspec|spec-and-spine|lay-and-land|RFC|topology|doctrine|spec')
fi

emit_traceability_summary "${doctrine_rules_display:-$doctrine_rules}" "$rfc_docs" "$rfc_doctrine_refs" "$spec_docs" "$spec_source_refs" "$spec_scenarios" "$topology_docs" "$topology_cross_refs" "$standards_docs" "$standards_cross_refs"
echo ""

# --- Executability and size (advisory: reported beside SHAPE_LEVEL, not gating) ---
is_git_toplevel=0
if git -C "$ROOT" rev-parse --is-inside-work-tree >/dev/null 2>&1; then
  git_top="$(git -C "$ROOT" rev-parse --show-toplevel 2>/dev/null || true)"
  if [ -n "$git_top" ] && [ "$(cd "$git_top" && pwd -P)" = "$ROOT" ]; then
    is_git_toplevel=1
  fi
fi

maturity_tier="undeclared"
if [ -n "${HAS_DIR:-}" ] && [ -f "$HAS_DIR/vision.md" ]; then
  raw_tier="$(grep -Eim1 '^[[:space:]]*[-*]*[[:space:]]*(\*{2}Maturity[[:space:]]+tier:?\*{2}:?|Maturity[[:space:]]+tier:)[[:space:]]*`?(personal-homelab|prototype|production-team|regulated-enterprise)([^[:alnum:]_-]|$)' "$HAS_DIR/vision.md" 2>/dev/null |
    grep -Eio '(personal-homelab|prototype|production-team|regulated-enterprise)' | awk 'NR == 1 { print tolower($0) }' || true)"
  [ -n "$raw_tier" ] && maturity_tier="$raw_tier"
fi

repo_files="$(list_repo_files | grep -Ev '(^|/)archive/' || true)"
governance_files=$(grep -Ec "$GOVERNANCE_RE" <<< "$repo_files" || true)
visible_code_files="$(grep -Ev "$GOVERNANCE_RE|^\.|/\.|^\$" <<< "$repo_files" || true)"
code_files=$(grep -Ec '.' <<< "$visible_code_files" || true)
test_tooling_visible=$(grep -Ec "$TEST_TOOLING_RE" <<< "$visible_code_files" || true)
ci_tooling_files=$(grep -Ec '^\.github/' <<< "$repo_files" || true)
product_files=$((code_files - test_tooling_visible))
test_tooling_files=$((test_tooling_visible + ci_tooling_files))

req_ids="$(list_mandatory_requirements | sort -u)"
req_unidentified=$(list_mandatory_requirements | grep -c '^-$' || true)
req_identified=$(grep -c '^REQ-' <<< "$req_ids" || true)
req_total=$((req_identified + req_unidentified))
req_cited=0
if [ "$req_identified" -gt 0 ]; then
  # A requirement is cited when its ID (hyphen or underscore form) appears in
  # any file outside the governance roots: a test, a guard script, a CI check.
  req_patterns="$(mktemp)"
  { grep '^REQ-' <<< "$req_ids"; grep '^REQ-' <<< "$req_ids" | tr '-' '_'; } > "$req_patterns"
  req_cited=$(cd "$ROOT" && { grep -Ev "$GOVERNANCE_RE|\.md\$|\.jsonl\$|^\$" <<< "$repo_files" || true; } |
    { xargs -r -d '\n' grep -IhoiFf "$req_patterns" 2>/dev/null || true; } |
    tr '_' '-' | tr '[:upper:]' '[:lower:]' | sort -u | wc -l)
  rm -f "$req_patterns"
fi
req_cited_pct=$((req_total > 0 ? req_cited * 100 / req_total : 0))

# Enforced rule: carries "Enforced by: `<path>`" naming an existing file. Reported, not scored.
rule_enforced=0
if [ -n "${HAS_DIR:-}" ]; then
  while IFS= read -r check_path; do
    [ -e "$ROOT/$check_path" ] && rule_enforced=$((rule_enforced + 1))
  done < <(grep -hoE 'Enforced by:[[:space:]]*`[^` ]+' "$HAS_DIR"/*.md 2>/dev/null | sed 's/.*`//')
fi

instruction_lines=0
for instruction_file in AGENTS.md CLAUDE.md GEMINI.md; do
  if [ -f "$ROOT/$instruction_file" ]; then
    lines=$(wc -l < "$ROOT/$instruction_file")
    if [ "$lines" -gt "$instruction_lines" ]; then instruction_lines=$lines; fi
  fi
done

gov_md_files="$(grep -E '^(about|\.syzygy|openspec|docs)/.*\.md$' <<< "$repo_files" || true)"
gov_doc_lines=""
if [ -n "$gov_md_files" ]; then
  gov_doc_lines="$(cd "$ROOT" && printf '%s\n' "$gov_md_files" | xargs -r -d '\n' wc -l 2>/dev/null | grep -Ev '^[[:space:]]*[0-9]+[[:space:]]+total$' | sort -rn || true)"
fi
largest_doc="$(head -n 1 <<< "$gov_doc_lines")"
doc_max_lines=$(awk '{ print $1 + 0 }' <<< "${largest_doc:-0}")
gov_total_lines=$(awk '{ s += $1 } END { print s + 0 }' <<< "$gov_doc_lines")

gov_dir_counts="$(grep -E "$GOVERNANCE_RE" <<< "$repo_files" | awk -F/ '
  NF > 0 {
    key = (NF >= 3) ? $1 "/" $2 "/" : $1 "/"
    c[key]++
  }
  END {
    for (k in c) printf "%d %s\n", c[k], k
  }
' | sort -rn || true)"

# Active change dwell time: oldest commit of the current contiguous incarnation
# of each unarchived change dir (only at a non-shallow git repo top-level).
stale_change_count=0
stale_change_names=""
if [ "$is_git_toplevel" -eq 1 ] && [ "$active_change_count" -gt 0 ]; then
  is_shallow="$(git -C "$ROOT" rev-parse --is-shallow-repository 2>/dev/null || echo false)"
  if [ "$is_shallow" = "true" ]; then
    stale_change_count="unknown"
  else
    now_epoch="$(date +%s)"
    stale_cutoff=$((now_epoch - ACTIVE_CHANGE_MAX_DAYS * 86400))
    while IFS= read -r change_dir; do
      [ -d "$change_dir" ] || continue
      rel_change="${change_dir#$ROOT/}"
      first_commit_epoch=""
      while IFS=' ' read -r sha epoch; do
        [ -n "$sha" ] || continue
        if [ -z "$(git -C "$ROOT" ls-tree -d "$sha" -- "$rel_change" 2>/dev/null || true)" ]; then
          break
        fi
        first_commit_epoch="$epoch"
      done < <(git -C "$ROOT" log --format='%H %ct' -- "$rel_change" 2>/dev/null || true)
      if [ -n "$first_commit_epoch" ] && [ "$first_commit_epoch" -lt "$stale_cutoff" ]; then
        stale_change_count=$((stale_change_count + 1))
        if [ "$stale_change_count" -le "$STALE_CHANGE_NAMES_MAX" ]; then
          stale_change_names="${stale_change_names}$(basename "$change_dir"),"
        fi
      fi
    done < <(list_active_change_dirs "$ROOT/openspec/changes")
    stale_change_names="${stale_change_names%,}"
    if [ "$stale_change_count" -gt "$STALE_CHANGE_NAMES_MAX" ]; then
      stale_change_names="${stale_change_names} (+$((stale_change_count - STALE_CHANGE_NAMES_MAX)) more)"
    fi
  fi
fi

# Local git apparatus share: % of last <=100 non-merge commits touching zero product files.
apparatus_commit_pct="unknown"
apparatus_commits=0
sampled_commits=0
if [ "$is_git_toplevel" -eq 1 ]; then
  commit_stats="$({ git -C "$ROOT" log --no-merges -n 100 --name-only --format='format:===COMMIT===' 2>/dev/null || true; } |
    GOV_RE="$GOVERNANCE_RE" TT_RE="$TEST_TOOLING_RE" awk '
      BEGIN { gov = ENVIRON["GOV_RE"]; tt = ENVIRON["TT_RE"] }
      function flush() {
        if (seen_files > 0) {
          total++
          if (product_files == 0) apparatus++
        }
      }
      /^===COMMIT===$/ { flush(); seen_files = 0; product_files = 0; next }
      /^[[:space:]]*$/ { next }
      {
        seen_files++
        if ($0 ~ gov || $0 ~ tt || $0 ~ /^\.|\/\./ || $0 ~ /^(AGENTS|CLAUDE|GEMINI)\.md$/) {
          next
        }
        product_files++
      }
      END { flush(); print total + 0, apparatus + 0 }
    ')"
  sampled_commits="$(awk '{ print $1 + 0 }' <<< "$commit_stats")"
  apparatus_commits="$(awk '{ print $2 + 0 }' <<< "$commit_stats")"
  if [ "$sampled_commits" -gt 0 ]; then
    apparatus_commit_pct=$((apparatus_commits * 100 / sampled_commits))
  fi
fi

# Optional external/network tracker telemetry (--telemetry).
open_epic_count="unknown"
stale_pr_count="unknown"
if [ "$TELEMETRY" -eq 1 ]; then
  if [ -d "$ROOT/.beads" ] && command -v bd >/dev/null 2>&1 && command -v jq >/dev/null 2>&1; then
    epic_json="$(run_with_timeout 15 bd -C "$ROOT" list --type epic --status open,in_progress,blocked --brief --json --limit 0 2>/dev/null || true)"
    if [ -n "$epic_json" ]; then
      parsed_epics="$(jq -r 'if type == "array" then length elif type == "object" and (.data | type == "array") then (.data | length) else empty end' <<< "$epic_json" 2>/dev/null || true)"
      [ -n "$parsed_epics" ] && open_epic_count="$parsed_epics"
    fi
  fi
  if [ "$is_git_toplevel" -eq 1 ] && command -v gh >/dev/null 2>&1 && command -v jq >/dev/null 2>&1; then
    pr_cutoff_date="$(date -u -d "$STALE_PR_MAX_DAYS days ago" +%Y-%m-%d 2>/dev/null || date -u -v-"${STALE_PR_MAX_DAYS}"d +%Y-%m-%d 2>/dev/null || true)"
    if [ -n "$pr_cutoff_date" ]; then
      pr_json="$(cd "$ROOT" && run_with_timeout 10 gh pr list --state open --limit 100 --search "updated:<$pr_cutoff_date sort:updated-asc" --json number 2>/dev/null || true)"
      if [ -n "$pr_json" ] && jq -e 'type == "array"' >/dev/null 2>&1 <<< "$pr_json"; then
        stale_pr_n="$(jq 'length' <<< "$pr_json")"
        stale_pr_count="$stale_pr_n"
        [ "$stale_pr_n" -ge 100 ] && stale_pr_count="100+"
      fi
    fi
  fi
fi

# An on-demand pillar records the failure that called for it as a "Trigger:"
# line in its README.
if [ "$rule_enforced" -gt "$doctrine_rules" ]; then rule_enforced=$doctrine_rules; fi
pillars_without_trigger=0
for pillar_dir in "${LAL_DIR:-}" "${LAY_DIR:-}" "${CRAFT_DIR:-}"; do
  [ -n "$pillar_dir" ] || continue
  grep -Eiq '^[-*[:space:]]*Trigger:\**[[:space:]]*[^[:space:]<]' "$pillar_dir/README.md" 2>/dev/null || pillars_without_trigger=$((pillars_without_trigger + 1))
done

size_flags=""
if [ "$instruction_lines" -gt "$INSTRUCTION_LINES_MAX" ]; then size_flags="${size_flags}instruction-file,"; fi
if [ "$governance_files" -gt "$DOC_FILES_FLOOR" ] && [ "$governance_files" -gt "$product_files" ]; then size_flags="${size_flags}docs-exceed-code,"; fi
if [ "$doc_max_lines" -gt "$DOC_LINES_MAX" ]; then size_flags="${size_flags}oversized-doc,"; fi
if [ "$gov_total_lines" -gt "$GOVERNANCE_LINES_MAX" ]; then size_flags="${size_flags}governance-lines,"; fi
if [ "$active_change_count" -gt "$ACTIVE_CHANGE_MAX" ] || { [ "$stale_change_count" != "unknown" ] && [ "$stale_change_count" -gt 0 ]; }; then size_flags="${size_flags}stale-changes,"; fi
size_flags="${size_flags%,}"

drag_flags=""
if [ "$sampled_commits" -ge "$APPARATUS_COMMIT_MIN_SAMPLE" ] &&
  [ "$apparatus_commit_pct" != "unknown" ] &&
  [ "$apparatus_commit_pct" -gt "$APPARATUS_COMMIT_PCT_MAX" ]; then
  drag_flags="${drag_flags}apparatus-tax,"
fi
if [ "$TELEMETRY" -eq 1 ]; then
  open_epic_cap=""
  case "$maturity_tier" in
    prototype) open_epic_cap=3 ;;
    personal-homelab) open_epic_cap=4 ;;
    production-team|undeclared) open_epic_cap=8 ;;
    regulated-enterprise) open_epic_cap="" ;;
  esac
  if [ -n "$open_epic_cap" ] && [[ "$open_epic_count" =~ ^[0-9]+$ ]] && [ "$open_epic_count" -gt "$open_epic_cap" ]; then
    drag_flags="${drag_flags}epic-sprawl,"
  fi
  if [ "$stale_pr_count" = "100+" ] || { [[ "$stale_pr_count" =~ ^[0-9]+$ ]] && [ "$stale_pr_count" -gt "$STALE_PR_MAX" ]; }; then
    drag_flags="${drag_flags}stale-prs,"
  fi
fi
drag_flags="${drag_flags%,}"

if [ -n "$size_flags" ]; then
  executable_shape="OVERGROWN"
elif [ "$req_total" -eq 0 ]; then
  executable_shape="NONE"
elif [ "$req_cited_pct" -lt "$REQ_CITED_PCT_MIN" ]; then
  executable_shape="UNPROVEN"
else
  executable_shape="EXECUTABLE"
fi

echo "## Executability and Size (advisory)"
echo "  Maturity tier: $maturity_tier"
echo "  Requirements cited by a test or check: $req_cited/$req_total ($req_cited_pct%, target $REQ_CITED_PCT_MIN% — delete stale uncited reqs before adding tests)"
echo "  Doctrine rules enforced by a check: $rule_enforced/$doctrine_rules (reported only — prose/judgment rules need no script)"
echo "  Longest instruction file: $instruction_lines lines (budget $INSTRUCTION_LINES_MAX)"
echo "  Governance files vs product files: $governance_files/$product_files (test/tooling incl. .github/: $test_tooling_files, total non-gov visible: $code_files; flagged above $DOC_FILES_FLOOR when governance exceeds product)"
echo "  Total governance lines: $gov_total_lines (budget $GOVERNANCE_LINES_MAX)"
echo "  Longest governance doc: $doc_max_lines lines (budget $DOC_LINES_MAX)${largest_doc:+ — ${largest_doc##* }}"
echo "  Active spec changes: $active_change_count (budget $ACTIVE_CHANGE_MAX; stale >${ACTIVE_CHANGE_MAX_DAYS}d: $stale_change_count${stale_change_names:+ — $stale_change_names})"
if [ "$is_git_toplevel" -eq 1 ]; then
  echo "  Apparatus-only commits (last $sampled_commits non-merge): $apparatus_commits/$sampled_commits (${apparatus_commit_pct}%)"
fi
if [ "$TELEMETRY" -eq 1 ]; then
  echo "  Open epics (bd): $open_epic_count"
  echo "  Stale open PRs >${STALE_PR_MAX_DAYS}d (gh): $stale_pr_count"
fi
echo "  On-demand pillars without a recorded trigger: $pillars_without_trigger"
echo "  Executable shape: $executable_shape${size_flags:+ ($size_flags)}"
echo "  Drag flags: ${drag_flags:-none}"
if [ -n "$gov_dir_counts" ]; then
  echo "  Governance files by directory:"
  while IFS= read -r line; do
    [ -n "$line" ] && echo "    - $line"
  done <<< "$(head -n 15 <<< "$gov_dir_counts")"
fi
if [ -n "$gov_doc_lines" ]; then
  echo "  Top 10 longest governance docs:"
  while IFS= read -r line; do
    [ -n "$line" ] && echo "    - $(sed -E 's/^[[:space:]]+//' <<< "$line")"
  done <<< "$(head -n 10 <<< "$gov_doc_lines")"
fi
echo ""

# --- Doctrine navigation layout ---
echo "## Doctrine Navigation (agent entry point)"
check_doctrine_router

superskill_pillars=0
for name in $superskill_pillar_names; do
  superskill_pillars=$((superskill_pillars + 1))
done
legacy_pillars=0
for name in $legacy_pillar_names; do
  legacy_pillars=$((legacy_pillars + 1))
done

if [ "$superskill_pillars" -gt 0 ] && [ "$legacy_pillars" -gt 0 ]; then
  doctrine_layout="MIXED"
elif [ "$superskill_pillars" -gt 0 ]; then
  doctrine_layout="SUPERSKILL"
elif [ "$legacy_pillars" -gt 0 ]; then
  doctrine_layout="LEGACY"
else
  doctrine_layout="NONE"
fi

echo "  Layout: $doctrine_layout (superskill subskills: $superskill_pillars/5, top-level pillar skills: $legacy_pillars/5)"
case "$doctrine_layout" in
  LEGACY|MIXED)
    echo "  Recommendation: consolidate into one '$DOCTRINE_SKILL' superskill —"
    echo "    five top-level pillar skills spend five global catalog entries where one router does."
    echo "    Move each SKILL.md to skills/$DOCTRINE_SKILL/subskills/<pillar>/SKILL.md, add the router,"
    echo "    and repoint inbound '/<pillar>' references. See references/local-skill-templates.md."
    ;;
  SUPERSKILL)
    if [ "$doctrine_router_valid" -eq 0 ]; then
      echo "  Recommendation: pillar subskills are installed but the '$DOCTRINE_SKILL' router is missing,"
      echo "    invalid, or does not link them — agents cannot discover the subskills without it."
    fi
    ;;
esac
echo ""

# --- Summary ---
echo "## Shape Summary"
pillars=0
[ -n "$(resolve_pillar "$ROOT/about/heart-and-soul" "$ROOT/.syzygy/governance/doctrine" "$ROOT/heart-and-soul")" ] && pillars=$((pillars + 1))
[ -n "$(resolve_design_contract_dir)" ] && pillars=$((pillars + 1))
[ -d "$ROOT/openspec" ] && pillars=$((pillars + 1))
[ -n "$(resolve_topology_dir)" ] && pillars=$((pillars + 1))
[ -n "$(resolve_standards_dir)" ] && pillars=$((pillars + 1))
# Count a root ARCHITECTURE.md as topology ONLY when no topology dir was found,
# so it is a true fallback and never double-counts the topology pillar.
[ -z "$(resolve_topology_dir)" ] && [ -f "$ROOT/ARCHITECTURE.md" ] && topology_present_by_file=1 || topology_present_by_file=0
[ "$topology_present_by_file" -eq 1 ] && pillars=$((pillars + 1))

skills=0
for name in $valid_skill_names; do
  skills=$((skills + 1))
done
template_skills=0
for name in $template_skill_names; do
  template_skills=$((template_skills + 1))
done

scaffolded_pillars=0
for state in "${doctrine_state:-absent}" "${law_state:-absent}" "${spec_state:-absent}" "${topology_state:-absent}" "${craft_state:-absent}"; do
  case "$state" in
    scaffolded|mixed|empty) scaffolded_pillars=$((scaffolded_pillars + 1)) ;;
  esac
done

echo "  Pillars present: $pillars/5"
echo "  Local skills installed: $skills/5"
echo "  Doctrine navigation layout: $doctrine_layout"
echo "  Pillars needing authoring: $scaffolded_pillars/5"
echo "  Local skill templates still uncustomized: $template_skills/5"

mature_traceability_gate="PASS"
if [ "$doctrine_rules" -eq 0 ] ||
  [ "$rfc_docs" -eq 0 ] ||
  [ "$rfc_doctrine_refs" -lt "$rfc_docs" ] ||
  [ "$spec_docs" -eq 0 ] ||
  [ "$spec_source_refs" -lt "$spec_docs" ] ||
  [ "$spec_scenarios" -lt "$spec_docs" ] ||
  [ "$topology_docs" -eq 0 ] ||
  [ "$topology_cross_refs" -eq 0 ] ||
  [ "$standards_docs" -eq 0 ] ||
  [ "$standards_cross_refs" -eq 0 ]; then
  mature_traceability_gate="FAIL"
fi

if [ "$pillars" -eq 0 ]; then
  shape_level="UNSHAPED"
  assessment="UNSHAPED — No knowledge architecture detected"
elif [ "$pillars" -eq 1 ]; then
  shape_level="NASCENT"
  assessment="NASCENT — Beginning to take shape"
elif [ "$pillars" -le 4 ]; then
  shape_level="STRUCTURED"
  assessment="STRUCTURED — $(( 5 - pillars )) pillar(s) missing"
elif [ "$pillars" -eq 5 ] && [ "$scaffolded_pillars" -gt 0 ]; then
  shape_level="SHAPED"
  assessment="SHAPED — Full structure present, but authored content is still incomplete"
elif [ "$pillars" -eq 5 ] && [ "$skills" -lt 5 ]; then
  shape_level="SHAPED"
  assessment="SHAPED — All pillars present, install remaining local skills"
elif [ "$pillars" -eq 5 ] && [ "$template_skills" -gt 0 ]; then
  shape_level="SHAPED"
  assessment="SHAPED — Pillars are authored, but local skill templates still need customization"
elif [ "$pillars" -eq 5 ] && [ "$mature_traceability_gate" = "FAIL" ]; then
  shape_level="SHAPED"
  assessment="SHAPED — Structure is complete, but traceability is not yet strong enough for mature status"
elif [ "$pillars" -eq 5 ] && [ "$skills" -eq 5 ]; then
  shape_level="MATURE"
  assessment="MATURE — Full shape with agent navigation"
fi

echo "  Assessment: $assessment"
echo ""
echo "## Machine Check"
echo "SHAPE_LEVEL=$shape_level"
echo "DOCTRINE_LAYOUT=$doctrine_layout"
echo "MATURE_TRACEABILITY_GATE=$mature_traceability_gate"
echo "MATURITY_TIER=$maturity_tier"
echo "ACTIVE_CHANGE_COUNT=$active_change_count"
echo "STALE_CHANGE_COUNT=$stale_change_count"
echo "ACTIVE_SPEC_COUNT=$spec_docs"
echo "ACTIVE_SPEC_SOURCE_COUNT=$spec_source_refs"
echo "ACTIVE_SPEC_SCENARIO_COUNT=$spec_scenarios"
echo "EXECUTABLE_SHAPE=$executable_shape"
echo "SHAPE_SIZE_FLAGS=${size_flags:-none}"
echo "DRAG_FLAGS=${drag_flags:-none}"
echo "REQ_COUNT=$req_total"
echo "REQ_TEST_CITED_COUNT=$req_cited"
echo "RULE_COUNT=$doctrine_rules"
echo "RULE_ENFORCED_COUNT=$rule_enforced"
echo "INSTRUCTION_FILE_LINES=$instruction_lines"
echo "GOVERNANCE_FILE_COUNT=$governance_files"
echo "CODE_FILE_COUNT=$code_files"
echo "PRODUCT_FILE_COUNT=$product_files"
echo "TEST_TOOLING_FILE_COUNT=$test_tooling_files"
echo "GOVERNANCE_DOC_MAX_LINES=$doc_max_lines"
echo "GOVERNANCE_TOTAL_LINES=$gov_total_lines"
echo "PILLARS_WITHOUT_TRIGGER=$pillars_without_trigger"
if [ "$is_git_toplevel" -eq 1 ]; then
  echo "APPARATUS_COMMIT_PCT_100=$apparatus_commit_pct"
fi
if [ "$TELEMETRY" -eq 1 ]; then
  echo "OPEN_EPIC_COUNT=$open_epic_count"
  echo "STALE_PR_COUNT=$stale_pr_count"
fi
