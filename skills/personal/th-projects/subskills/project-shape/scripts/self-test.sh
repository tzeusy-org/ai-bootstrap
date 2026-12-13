#!/usr/bin/env bash
# self-test.sh — Regression checks for project-shape scaffolding and scanning.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
SCAN_SCRIPT="$SCRIPT_DIR/shape-scan.sh"
INIT_SCRIPT="$SCRIPT_DIR/shape-init.sh"
FIXTURES_DIR="$(cd "$SCRIPT_DIR/.." && pwd)/tests/fixtures"

TMP_ROOT="$(mktemp -d)"
trap 'rm -rf "$TMP_ROOT"' EXIT

pass_count=0

fail() {
  echo "FAIL: $1" >&2
  exit 1
}

assert_contains() {
  local haystack="$1" needle="$2" label="$3"
  if ! grep -Fq "$needle" <<< "$haystack"; then
    fail "$label (missing: $needle)"
  fi
}

assert_not_contains() {
  local haystack="$1" needle="$2" label="$3"
  if grep -Fq "$needle" <<< "$haystack"; then
    fail "$label (unexpected: $needle)"
  fi
}

run_case() {
  local name="$1"
  shift
  echo "== $name =="
  "$@"
  pass_count=$((pass_count + 1))
}

# Four authored pillars with legacy top-level navigators; no craft-and-care.
write_four_pillar_repo() {
  local repo="$1" s
  mkdir -p \
    "$repo/about/heart-and-soul" \
    "$repo/about/legends-and-lore/rfcs" \
    "$repo/about/lay-and-land" \
    "$repo/openspec/changes/core/specs/core"

  cat > "$repo/about/heart-and-soul/vision.md" <<'EOF'
# Vision

Real doctrine for a four-pillar project.

## Non-Negotiable Rules
1. Rule one.
EOF
  cat > "$repo/about/legends-and-lore/rfcs/0001-x.md" <<'EOF'
# RFC 0001

Implements doctrine from vision.md.
EOF
  cat > "$repo/about/lay-and-land/components.md" <<'EOF'
# Components

Topology reflects RFC and spec boundaries.
EOF
  cat > "$repo/openspec/changes/core/specs/core/spec.md" <<'EOF'
# Spec

Source: RFC 0001

### Scenario: one
- **WHEN** x
- **THEN** y
EOF

  for s in heart-and-soul legends-and-lore spec-and-spine lay-and-land; do
    mkdir -p "$repo/.claude/skills/$s"
    cat > "$repo/.claude/skills/$s/SKILL.md" <<EOF
---
name: $s
description: Use when reading $s.
---

# $s
EOF
  done
}

case_fresh_scaffold_not_mature() {
  local repo="$TMP_ROOT/fresh"
  local out
  bash "$INIT_SCRIPT" "$repo" --pillars=all --tools=claude >/dev/null
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Assessment: SHAPED — Full structure present, but authored content is still incomplete" "fresh scaffold should not be mature"
  assert_contains "$out" "Pillars needing authoring: 5/5" "fresh scaffold should report scaffolded pillars"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "shaped threshold should be machine-checkable"
  assert_contains "$out" "MATURE_TRACEABILITY_GATE=FAIL" "failed mature traceability threshold should be machine-checkable"
  assert_not_contains "$out" "Assessment: MATURE" "fresh scaffold must never report mature"
}

case_invalid_frontmatter_rejected() {
  local repo="$TMP_ROOT/invalid-frontmatter"
  local out
  mkdir -p "$repo/about/heart-and-soul" "$repo/.claude/skills/heart-and-soul"
  cat > "$repo/about/heart-and-soul/vision.md" <<'EOF'
# Vision

This project exists to make shape audits trustworthy.
EOF
  cat > "$repo/.claude/skills/heart-and-soul/SKILL.md" <<'EOF'
---
name: heart-and-soul
description: Use when grounding implementation work in the project's doctrine.
metadata: not-supported
---

# Heart and Soul

Read the doctrine before making foundational decisions.
EOF
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INVALID] unsupported frontmatter key(s): metadata" "unsupported frontmatter key should be rejected"
}

case_invalid_skill_cannot_satisfy_maturity() {
  local repo="$TMP_ROOT/invalid-skill-maturity"
  local out skill_file

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
  awk '{ print; if ($0 ~ /^description:/) print "metadata: not-supported" }' \
    "$skill_file" > "$skill_file.tmp"
  mv "$skill_file.tmp" "$skill_file"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INVALID] unsupported frontmatter key(s): metadata" "invalid mature-fixture skill should be reported"
  assert_contains "$out" "Local skills installed: 4/5" "only valid local skills may count toward maturity"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "an invalid local skill must prevent mature status"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "file presence alone must not satisfy the local-skill gate"
}

case_misnamed_skill_cannot_satisfy_maturity() {
  local repo="$TMP_ROOT/misnamed-skill-maturity"
  local out skill_file

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
  awk '
    /^name:[[:space:]]*heart-and-soul[[:space:]]*$/ {
      print "name: wrong-valid-slug"
      next
    }
    { print }
  ' "$skill_file" > "$skill_file.tmp"
  mv "$skill_file.tmp" "$skill_file"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INVALID] name must match expected local skill 'heart-and-soul'" "valid-slug name mismatch should be rejected"
  assert_contains "$out" "Local skills installed: 4/5" "a misnamed skill must not count toward maturity"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "a misnamed local skill must prevent mature status"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "directory presence with the wrong skill name must not satisfy the local-skill gate"
}

case_duplicate_skill_name_cannot_satisfy_maturity() {
  local repo="$TMP_ROOT/duplicate-skill-name-maturity"
  local out skill_file

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
  awk '
    { print }
    /^name:[[:space:]]*heart-and-soul[[:space:]]*$/ {
      print "name: wrong-valid-slug"
    }
  ' "$skill_file" > "$skill_file.tmp"
  mv "$skill_file.tmp" "$skill_file"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INVALID] duplicate name key" "duplicate required YAML key should be rejected"
  assert_contains "$out" "Local skills installed: 4/5" "a duplicate-name skill must not count toward maturity"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "a duplicate-name local skill must prevent mature status"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "duplicate YAML keys must not satisfy the local-skill gate"
}

case_duplicate_skill_description_cannot_satisfy_maturity() {
  local repo="$TMP_ROOT/duplicate-skill-description-maturity"
  local out skill_file

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
  awk '
    { print }
    /^description:/ {
      print "description: A conflicting second description."
    }
  ' "$skill_file" > "$skill_file.tmp"
  mv "$skill_file.tmp" "$skill_file"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INVALID] duplicate description key" "duplicate description YAML key should be rejected"
  assert_contains "$out" "Local skills installed: 4/5" "a duplicate-description skill must not count toward maturity"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "a duplicate-description local skill must prevent mature status"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "duplicate description keys must not satisfy the local-skill gate"
}

case_nonscalar_skill_description_cannot_satisfy_maturity() {
  local repo="$TMP_ROOT/nonscalar-skill-description-maturity"
  local out skill_file

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
  awk '
    /^description:/ {
      print "description: [not, a, string]"
      next
    }
    { print }
  ' "$skill_file" > "$skill_file.tmp"
  mv "$skill_file.tmp" "$skill_file"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INVALID] description must be a conservative YAML string scalar" "list-valued description should be rejected"
  assert_contains "$out" "Local skills installed: 4/5" "a non-scalar-description skill must not count toward maturity"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "a non-scalar-description skill must prevent mature status"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "non-string YAML descriptions must not satisfy the local-skill gate"
}

case_adversarial_yaml_frontmatter_cannot_satisfy_maturity() {
  local scenario repo out skill_file

  for scenario in date hex boolean null spaced-name spaced-description bogus-key indented; do
    repo="$TMP_ROOT/adversarial-yaml-$scenario"
    cp -R "$FIXTURES_DIR/mature-layout" "$repo"
    skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
    awk -v scenario="$scenario" '
      /^description:/ && scenario == "date" {
        print "description: 2026-08-10"
        next
      }
      /^description:/ && scenario == "hex" {
        print "description: 0x10"
        next
      }
      /^description:/ && scenario == "boolean" {
        print "description: true # prose"
        next
      }
      /^description:/ && scenario == "null" {
        print "description: null # prose"
        next
      }
      { print }
      /^name:/ && scenario == "spaced-name" {
        print "name : wrong-valid-slug"
      }
      /^description:/ && scenario == "spaced-description" {
        print "description : [bad]"
      }
      /^name:/ && scenario == "bogus-key" {
        print "bogus : value"
      }
      /^description:/ && scenario == "indented" {
        print "  bad: value"
      }
    ' "$skill_file" > "$skill_file.tmp"
    mv "$skill_file.tmp" "$skill_file"

    out="$(bash "$SCAN_SCRIPT" "$repo")"
    assert_contains "$out" "[INVALID]" "$scenario adversarial YAML should be rejected"
    assert_contains "$out" "Local skills installed: 4/5" "$scenario adversarial YAML must not count toward maturity"
    assert_contains "$out" "SHAPE_LEVEL=SHAPED" "$scenario adversarial YAML must prevent mature status"
    assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "$scenario adversarial YAML must not satisfy the local-skill gate"
  done
}

write_frontmatter_rejection_skill() {
  local skill_file="$1" scenario="$2" index

  {
    printf '%s\n' '---'
    if [ "$scenario" = "tab-name" ]; then
      printf 'name:\theart-and-soul\n'
    else
      printf '%s\n' 'name: heart-and-soul'
    fi

    case "$scenario" in
      colon-at-eol)
        printf '%s\n' 'description: Use:'
        ;;
      tab-description)
        printf 'description:\tUse when reading project doctrine.\n'
        ;;
      inconsistent-block-indent)
        printf '%s\n' 'description: >' '  Use when reading project doctrine.' ' misindented continuation'
        ;;
      inline-control)
        printf 'description: Use when reading\001 project doctrine.\n'
        ;;
      block-control)
        printf 'description: >\n  Use when reading\001 project doctrine.\n'
        ;;
      inline-lone-less)
        printf '%s\n' 'description: Use when a value is < the project limit.'
        ;;
      inline-lone-greater)
        printf '%s\n' 'description: Use when a value is > the project limit.'
        ;;
      inline-empty-angles)
        printf '%s\n' 'description: Use when a value contains <> markers.'
        ;;
      block-lone-less)
        printf '%s\n' 'description: >' '  Use when a value is < the project limit.'
        ;;
      block-lone-greater)
        printf '%s\n' 'description: >' '  Use when a value is > the project limit.'
        ;;
      block-empty-angles)
        printf '%s\n' 'description: >' '  Use when a value contains <> markers.'
        ;;
      inline-overlength-spaces)
        printf 'description: Use'
        index=0
        while [ "$index" -lt 1100 ]; do
          printf ' '
          index=$((index + 1))
        done
        printf 'when reading project doctrine.\n'
        ;;
      block-overlength-spaces)
        printf 'description: >\n  Use'
        index=0
        while [ "$index" -lt 1100 ]; do
          printf ' '
          index=$((index + 1))
        done
        printf 'when reading project doctrine.\n'
        ;;
      duplicate-same-name)
        printf '%s\n' 'name: heart-and-soul' 'description: Use when reading project doctrine.'
        ;;
      quoted-unsupported-key)
        printf '%s\n' 'description: Use when reading project doctrine.' '"metadata": not-supported'
        ;;
      tab-name)
        printf '%s\n' 'description: Use when reading project doctrine.'
        ;;
      *)
        fail "unknown canonical rejection scenario: $scenario"
        ;;
    esac

    printf '%s\n' '---' '' '# Heart and Soul' '' 'Read doctrine before foundational work.'
  } > "$skill_file"
}

case_invalid_frontmatter_cannot_satisfy_maturity() {
  local scenario repo out skill_file

  for scenario in \
    colon-at-eol \
    tab-name \
    tab-description \
    inconsistent-block-indent \
    inline-control \
    block-control \
    inline-lone-less \
    inline-lone-greater \
    inline-empty-angles \
    block-lone-less \
    block-lone-greater \
    block-empty-angles \
    inline-overlength-spaces \
    block-overlength-spaces \
    duplicate-same-name \
    quoted-unsupported-key; do
    repo="$TMP_ROOT/canonical-rejection-$scenario"
    cp -R "$FIXTURES_DIR/mature-layout" "$repo"
    skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
    write_frontmatter_rejection_skill "$skill_file" "$scenario"

    out="$(bash "$SCAN_SCRIPT" "$repo")"
    assert_contains "$out" "[INVALID]" "$scenario invalid or locally unsupported frontmatter should be rejected"
    assert_contains "$out" "Local skills installed: 4/5" "$scenario rejected skill must not count toward maturity"
    assert_contains "$out" "SHAPE_LEVEL=SHAPED" "$scenario rejected skill must prevent mature status"
    assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "$scenario rejected skill must not satisfy the local-skill gate"
  done
}

case_yaml_validator_unavailable_cannot_satisfy_maturity() {
  local repo="$TMP_ROOT/yaml-validator-unavailable"
  local out

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  out="$(PATH=/usr/bin:/bin bash "$SCAN_SCRIPT" "$repo")"

  assert_contains "$out" "[UNVERIFIED] YAML validator unavailable: uv is required" "missing validator runtime should be distinguished from invalid metadata"
  assert_contains "$out" "Local skills installed: 0/5" "unverified local skills must not count toward maturity"
  assert_contains "$out" "SHAPE_LEVEL=SHAPED" "unverified local skills must prevent mature status"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "validator unavailability must fail the local-skill gate closed"
}

write_canonical_acceptance_skill() {
  local skill_file="$1" scenario="$2"

  {
    printf '%s\n' '---'
    if [ "$scenario" = "quoted-name" ]; then
      printf '%s\n' 'name: "heart-and-soul"'
    else
      printf '%s\n' 'name: heart-and-soul'
    fi

    case "$scenario" in
      quoted-name)
        printf '%s\n' 'description: Use when reading project doctrine.'
        ;;
      quoted-date)
        printf '%s\n' 'description: "2026-08-10"'
        ;;
      quoted-boolean)
        printf '%s\n' 'description: "true"'
        ;;
      quoted-specials)
        printf '%s\n' 'description: "Use: when reading # project doctrine."'
        ;;
      inline-comment)
        printf '%s\n' 'description: Use when reading project doctrine. # authoring note'
        ;;
      explicit-block-indent)
        printf '%s\n' 'description: >2-' '  Use when reading project doctrine.'
        ;;
      *)
        fail "unknown canonical acceptance scenario: $scenario"
        ;;
    esac

    printf '%s\n' '---' '' '# Heart and Soul' '' 'Read doctrine before foundational work.'
  } > "$skill_file"
}

case_canonical_yaml_strings_can_satisfy_maturity() {
  local scenario repo out skill_file

  for scenario in \
    quoted-name \
    quoted-date \
    quoted-boolean \
    quoted-specials \
    inline-comment \
    explicit-block-indent; do
    repo="$TMP_ROOT/canonical-acceptance-$scenario"
    cp -R "$FIXTURES_DIR/mature-layout" "$repo"
    skill_file="$repo/.claude/skills/doctrine/subskills/heart-and-soul/SKILL.md"
    write_canonical_acceptance_skill "$skill_file" "$scenario"

    out="$(bash "$SCAN_SCRIPT" "$repo")"
    assert_not_contains "$out" ".claude/skills/doctrine/subskills/heart-and-soul/ [INVALID]" "$scenario canonical string metadata should remain valid"
    assert_contains "$out" "Local skills installed: 5/5" "$scenario valid skill should count toward maturity"
    assert_contains "$out" "SHAPE_LEVEL=MATURE" "$scenario valid YAML string metadata should preserve maturity"
  done
}

case_authored_repo_can_be_mature() {
  local repo="$FIXTURES_DIR/mature-layout"
  local out

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Assessment: MATURE — Full shape with agent navigation" "authored repo should be mature"
  assert_contains "$out" "Pillars needing authoring: 0/5" "authored repo should not report scaffolded pillars"
  assert_contains "$out" "EXECUTABLE_SHAPE=EXECUTABLE" "five pillars with cited requirements and small docs stay executable"
  assert_contains "$out" "PILLARS_WITHOUT_TRIGGER=0" "recorded pillar triggers should be recognized"
}

case_four_pillars_without_craft_not_mature() {
  local repo="$TMP_ROOT/no-craft"
  local out
  write_four_pillar_repo "$repo"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[ABSENT] about/craft-and-care/" "missing craft-and-care should be reported absent"
  assert_contains "$out" "Pillars present: 4/5" "four authored pillars should count 4/5"
  assert_contains "$out" "Assessment: STRUCTURED" "four pillars without craft-and-care should be structured"
  assert_not_contains "$out" "Assessment: MATURE" "four pillars without craft-and-care must never be mature"
}

case_syzygy_canon_detected() {
  local repo="$TMP_ROOT/syzygy-canon"
  local out
  mkdir -p \
    "$repo/.syzygy/governance/doctrine" \
    "$repo/.syzygy/governance/contracts" \
    "$repo/.syzygy/governance/policies" \
    "$repo/.syzygy/map"

  cat > "$repo/.syzygy/governance/doctrine/vision.md" <<'EOF'
# Vision

Real doctrine maintained under the optional .syzygy canon.

## Non-Negotiable Rules
1. Rule one.
EOF

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[FOUND] .syzygy/governance/doctrine/" ".syzygy doctrine home should be detected as pillar 1"
  assert_contains "$out" "[SYZYGY-CANON] Doctrine maintained under .syzygy/governance/doctrine/" "syzygy canon should be labeled"
  assert_not_contains "$out" "[ABSENT] about/heart-and-soul/" "doctrine must not be reported absent under the .syzygy canon"
  assert_not_contains "$out" "[DUAL-CANON]" "single-canon repo must not warn about dual canon"

  # shape-init must refuse to scaffold an about/ mirror of a .syzygy pillar
  printf '%s\n' '# Local standards' > "$repo/.syzygy/governance/policies/engineering-bar.md"
  out="$(bash "$INIT_SCRIPT" "$repo" --pillars=1,5 --tools=claude)"
  assert_contains "$out" "[SKIPPED] .syzygy/governance/doctrine/ exists" "init must not scaffold an about/ mirror over the .syzygy canon"
  [ -d "$repo/about/heart-and-soul" ] && fail "init created a forbidden about/heart-and-soul mirror"

  local navigator="$repo/.claude/skills/doctrine/subskills/craft-and-care/SKILL.md"
  assert_contains "$(cat "$navigator")" ".syzygy/governance/policies/engineering-bar.md" "use the actual standards"
  assert_not_contains "$(cat "$navigator")" "about/craft-and-care/" "do not send readers to an absent mirror"

  local legacy="$TMP_ROOT/skills-only"
  mkdir -p "$legacy/docs/engineering"
  printf '%s\n' '# Local guidelines' > "$legacy/docs/engineering/engineering-bar.md"
  bash "$INIT_SCRIPT" "$legacy" --skills-only --pillars=5 --tools=codex >/dev/null
  navigator="$legacy/.codex/skills/doctrine/subskills/craft-and-care/SKILL.md"
  assert_contains "$(cat "$navigator")" "docs/engineering/engineering-bar.md" "honor existing standards"

  # Dual canon must warn
  mkdir -p "$repo/about/heart-and-soul"
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[DUAL-CANON]" "dual canon must be warned about"
}

# Namespaced VIS-n/SEC-n rules count, the decisions layer resolves, and an
# unrecognized rule format renders Unknown, not zero.
case_syzygy_doctrine_rules_and_decisions() {
  local repo="$TMP_ROOT/syzygy-rules"
  local out
  mkdir -p \
    "$repo/.syzygy/governance/doctrine" \
    "$repo/.syzygy/governance/decisions"

  cat > "$repo/.syzygy/governance/doctrine/vision.md" <<'EOF'
# Vision

Real doctrine using namespaced bold-paragraph rules.

**VIS-1 — Comprehensible truth first.** Full rule text here.

**VIS-2 — No evidence means Unknown.** Full rule text here.
EOF

  cat > "$repo/.syzygy/governance/doctrine/security.md" <<'EOF'
# Security

**SEC-1 — Authenticated by default.** Full rule text here.
EOF

  cat > "$repo/.syzygy/governance/decisions/SURFACE-DECISION-RECORD.md" <<'EOF'
# Surface decision record

SDR-1: an owner-ratified decision.
EOF

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Doctrine rules detected: 3" "namespaced VIS-n/SEC-n rules should be counted across doctrine files"
  assert_contains "$out" "Decisions layer: [FOUND] .syzygy/governance/decisions/ (1 markdown files)" "the .syzygy decisions layer should resolve"

  # Authored doctrine with an unrecognizable rule format renders Unknown,
  # never a false zero.
  local repo2="$TMP_ROOT/syzygy-rules-unknown"
  mkdir -p "$repo2/.syzygy/governance/doctrine"
  cat > "$repo2/.syzygy/governance/doctrine/vision.md" <<'EOF'
# Vision

Authored doctrine whose rules are stated in prose paragraphs with no
numbered list and no namespaced identifiers at line starts.
EOF
  out="$(bash "$SCAN_SCRIPT" "$repo2")"
  assert_contains "$out" "Doctrine rules detected: Unknown" "unrecognized rule format must render Unknown"
  assert_not_contains "$out" "Doctrine rules detected: 0" "unrecognized rule format must never render a false zero"
  assert_contains "$out" "Decisions layer: [ABSENT]" "missing decisions layer should be reported absent"
}

case_numbered_heading_doctrine_rules() {
  local repo="$TMP_ROOT/numbered-heading-rules"
  local out

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  cat > "$repo/about/heart-and-soul/vision.md" <<'EOF'
# Vision

Authored doctrine using numbered principle headings.

## Non-Negotiable Principles

### 1. Preserve user-owned history

Full rule text here.

### 2. Refuse unproved meaning

Full rule text here.
EOF

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Doctrine rules detected: 2" "numbered principle headings should count as doctrine rules"
  assert_contains "$out" "MATURE_TRACEABILITY_GATE=PASS" "numbered principle headings should satisfy the mature doctrine threshold"
  assert_contains "$out" "SHAPE_LEVEL=MATURE" "an otherwise mature project should remain mature with numbered principle headings"
}

case_numbered_heading_outside_doctrine_rules() {
  local repo="$TMP_ROOT/numbered-heading-outside-rules"
  local out

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  cat > "$repo/about/heart-and-soul/vision.md" <<'EOF'
# Vision

Authored doctrine whose only numbered headings are a roadmap, not rules.

## Roadmap

### 1. Prototype

Build the first prototype.

### 2. Release

Publish after verification.
EOF

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Doctrine rules detected: Unknown" "numbered headings outside a non-negotiable section must not count as doctrine rules"
  assert_contains "$out" "MATURE_TRACEABILITY_GATE=FAIL" "roadmap headings must not satisfy the mature doctrine threshold"
  assert_not_contains "$out" "SHAPE_LEVEL=MATURE" "roadmap headings must not create a false mature result"
}

case_legacy_layout_detected() {
  local repo="$FIXTURES_DIR/legacy-layout"
  local out
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Contracts: 1 documents in docs/rfcs/ (1 authored)" "legacy RFC location should be detected"
  assert_contains "$out" "[FOUND] ARCHITECTURE.md (legacy single-file topology)" "legacy topology file should be detected"
  assert_contains "$out" "Assessment: MATURE — Full shape with agent navigation" "legacy fixture should still qualify as mature"
}

case_html_comments_do_not_trigger_scaffold() {
  local repo="$TMP_ROOT/html-comments"
  local out
  write_four_pillar_repo "$repo"
  printf '\n<!-- editorial note retained intentionally -->\n' >> "$repo/about/heart-and-soul/vision.md"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Content: AUTHORED" "html comments should not force scaffold classification"
  assert_not_contains "$out" "Content: MIXED" "html comments alone should not create mixed state"
}

case_architecture_file_does_not_double_count_topology() {
  # A topology dir plus a root ARCHITECTURE.md must count topology once.
  local repo="$TMP_ROOT/arch-plus-topology"
  local out
  write_four_pillar_repo "$repo"
  cat > "$repo/ARCHITECTURE.md" <<'EOF'
# Architecture

Legacy single-file topology, kept alongside about/lay-and-land/ during migration.
EOF

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Pillars present: 4/5" "topology dir + ARCHITECTURE.md must count topology once (4/5, not 5/5)"
  assert_not_contains "$out" "Pillars present: 5/5" "ARCHITECTURE.md must not double-count the already-counted topology dir"
}

case_reviews_only_do_not_create_design_pillar() {
  local repo="$TMP_ROOT/reviews-only"
  local out
  mkdir -p "$repo/docs/reviews"
  cat > "$repo/docs/reviews/r1.md" <<'EOF'
# Review

Review notes only.
EOF
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[ABSENT] about/legends-and-lore/" "review-only docs should not count as design pillar"
  assert_contains "$out" "docs/reviews/ without RFCs/ADRs" "review-only docs should emit a hint"
  assert_contains "$out" "Assessment: UNSHAPED" "review-only docs should not inflate maturity"
}

case_property_agent_active_specs_ignore_archive() {
  local repo="$TMP_ROOT/property-agent"
  local out

  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  rm -rf "$repo/openspec"
  cp -R "$FIXTURES_DIR/property-agent-openspec/openspec" "$repo/openspec"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Changes: 1 active spec changes" "archive container should not count as an active change"
  assert_not_contains "$out" "2026-03-19-retired-listing-search" "archived changes should not be reported as active"
  assert_contains "$out" "Content: AUTHORED" "archived scaffolds and literal angle-bracket URLs should not mark active specs mixed"
  assert_not_contains "$out" "Content: MIXED" "literal URL parameters must not be treated as scaffold tokens"
  assert_contains "$out" "Specs with source references: 2/2" "traceability should use canonical plus active-change specs only"
  assert_contains "$out" "Specs with scenarios: 2/2" "scenario coverage should use the active spec corpus"
  assert_contains "$out" "ACTIVE_CHANGE_COUNT=1" "active change count should be machine-checkable"
  assert_contains "$out" "ACTIVE_SPEC_COUNT=2" "active spec count should be machine-checkable"
  assert_contains "$out" "MATURE_TRACEABILITY_GATE=PASS" "mature traceability threshold should be machine-checkable"
  assert_contains "$out" "SHAPE_LEVEL=MATURE" "final maturity level should be machine-checkable"
}

case_template_angle_brackets_remain_scaffolded() {
  local repo="$TMP_ROOT/template-angle-brackets"
  local out

  mkdir -p "$repo/about/legends-and-lore/rfcs"
  cat > "$repo/about/legends-and-lore/rfcs/0001-template.md" <<'EOF'
# RFC 0001: <Title>

**Author:** <name>

## Design

Describe the contract.
EOF

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "Content: SCAFFOLDED" "RFC title and author template tokens should remain scaffold markers"
  assert_contains "$out" "Contracts: 1 documents in about/legends-and-lore/rfcs/ (0 authored)" "template RFC should not count as authored"
}

case_fresh_scaffold_installs_doctrine_superskill() {
  local repo="$TMP_ROOT/doctrine-superskill"
  local out
  bash "$INIT_SCRIPT" "$repo" --pillars=all --tools=claude >/dev/null
  [ -f "$repo/.claude/skills/doctrine/SKILL.md" ] || fail "scaffold should install the doctrine router"
  [ -f "$repo/.claude/skills/doctrine/subskills/craft-and-care/SKILL.md" ] || fail "scaffold should install pillar navigators as subskills"
  [ -e "$repo/.claude/skills/craft-and-care" ] && fail "scaffold must not install pillar skills at the top level"
  local entry
  for entry in "$repo/about/craft-and-care/engineering-bar.md" \
               "$repo/.claude/skills/doctrine/subskills/craft-and-care/SKILL.md"; do
    if ! grep -Fq '/th-engineering' "$entry" || ! grep -Fq 'subskills/engineering-bar/SKILL.md' "$entry"; then
      fail "$entry must route to the shared engineering bar"
    fi
  done
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "DOCTRINE_LAYOUT=SUPERSKILL" "scaffolded navigation should report the superskill layout"
  assert_contains "$out" "Local skills installed: 5/5" "pillar subskills should count toward local-skill coverage"
  assert_contains "$out" ".claude/skills/doctrine/subskills/heart-and-soul/ [VALID" "subskill path should be reported"
}

case_legacy_pillar_skills_flagged_for_consolidation() {
  local repo="$TMP_ROOT/doctrine-legacy"
  local out pillar
  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  mkdir -p "$repo/.claude/skills"
  for pillar in heart-and-soul legends-and-lore spec-and-spine lay-and-land craft-and-care; do
    mv "$repo/.claude/skills/doctrine/subskills/$pillar" "$repo/.claude/skills/$pillar"
  done
  rm -rf "$repo/.claude/skills/doctrine"
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "DOCTRINE_LAYOUT=LEGACY" "top-level pillar skills should report the legacy layout"
  assert_contains "$out" "[VALID, LEGACY LAYOUT]" "each legacy pillar skill should be labelled"
  assert_contains "$out" "consolidate into one 'doctrine' superskill" "legacy layout should carry consolidation guidance"
  assert_contains "$out" "Local skills installed: 5/5" "legacy layout still provides navigation coverage"
}

case_doctrine_router_must_link_every_subskill() {
  local repo="$TMP_ROOT/doctrine-unlinked"
  local out
  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  grep -v "subskills/craft-and-care/SKILL.md" "$repo/.claude/skills/doctrine/SKILL.md" > "$repo/.claude/skills/doctrine/SKILL.md.tmp"
  mv "$repo/.claude/skills/doctrine/SKILL.md.tmp" "$repo/.claude/skills/doctrine/SKILL.md"
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "[INCOMPLETE ROUTER] routing table missing: craft-and-care" "a router that drops a subskill link should be reported"
  assert_contains "$out" "agents cannot discover the subskills without it" "an incomplete router should carry remediation guidance"
}

case_default_scaffold_is_minimal() {
  local repo="$TMP_ROOT/minimal-scaffold"
  bash "$INIT_SCRIPT" "$repo" --tools=claude >/dev/null
  [ -f "$repo/about/heart-and-soul/vision.md" ] || fail "default scaffold should create the vision"
  [ -d "$repo/openspec" ] || fail "default scaffold should create openspec/"
  [ -e "$repo/about/legends-and-lore" ] && fail "default scaffold must not create on-demand pillars"
  [ -e "$repo/.claude/skills/doctrine/subskills/lay-and-land" ] && fail "default scaffold must not install navigators for absent pillars"
  assert_not_contains "$(cat "$repo/.claude/skills/doctrine/SKILL.md")" "subskills/lay-and-land/SKILL.md" "router must link only installed navigators"
}

case_small_project_is_executable() {
  local out
  out="$(bash "$SCAN_SCRIPT" "$FIXTURES_DIR/small-layout")"
  assert_contains "$out" "EXECUTABLE_SHAPE=EXECUTABLE" "a vision plus specs cited by tests should be executable"
  assert_contains "$out" "REQ_TEST_CITED_COUNT=3" "each cited requirement should be counted once"
  assert_contains "$out" "RULE_ENFORCED_COUNT=1" "a rule naming an existing check should count as enforced"
  assert_contains "$out" "SHAPE_LEVEL=STRUCTURED" "the presence-based level keeps reporting during the transition"
}

case_uncited_requirements_are_unproven() {
  local repo="$TMP_ROOT/uncited" out
  cp -R "$FIXTURES_DIR/small-layout" "$repo"
  rm -rf "$repo/tests"
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "REQ_TEST_CITED_COUNT=0" "requirements without a citing test must not count"
  assert_contains "$out" "EXECUTABLE_SHAPE=UNPROVEN" "uncited requirements should be unproven"
  assert_contains "$out" "RULE_ENFORCED_COUNT=0" "a rule naming a missing check must not count as enforced"
}

case_overgoverned_project_is_overgrown() {
  local repo="$TMP_ROOT/overgoverned" out i
  cp -R "$FIXTURES_DIR/mature-layout" "$repo"
  mkdir -p "$repo/about/legends-and-lore/decisions"
  for i in $(seq 1 320); do echo "- Rule $i: trace the act before acting."; done > "$repo/AGENTS.md"
  for i in $(seq 1 300); do printf '## Decision %s\n\nDecided, then superseded.\n\n' "$i"; done > "$repo/about/legends-and-lore/decisions/log.md"
  for i in $(seq 1 15); do echo "# Review round $i" > "$repo/about/legends-and-lore/decisions/round-$i.md"; done
  sed -i '/^Trigger:/d' "$repo/about/lay-and-land/README.md"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "EXECUTABLE_SHAPE=OVERGROWN" "size over budget should be overgrown despite cited requirements"
  assert_contains "$out" "SHAPE_SIZE_FLAGS=instruction-file,docs-exceed-code,oversized-doc" "each exceeded size budget should be named"
  assert_contains "$out" "PILLARS_WITHOUT_TRIGGER=1" "a pillar without a recorded trigger should be counted"
  assert_contains "$out" "SHAPE_LEVEL=MATURE" "new keys must not change SHAPE_LEVEL during the transition"
  assert_contains "$out" "MATURE_TRACEABILITY_GATE=PASS" "new keys must not change the traceability gate during the transition"
  mkdir -p "$repo/about/archive" && mv "$repo/about/legends-and-lore/decisions" "$repo/about/archive/"
  assert_contains "$(bash "$SCAN_SCRIPT" "$repo")" "SHAPE_SIZE_FLAGS=instruction-file" "history under an archive folder is not counted as live governance"
}

case_test_tooling_cannot_hide_docs_exceed_code() {
  local repo="$TMP_ROOT/test-tooling-split" out i
  cp -R "$FIXTURES_DIR/small-layout" "$repo"
  mkdir -p "$repo/docs/notes" "$repo/src" "$repo/tests" "$repo/scripts" "$repo/migrations" "$repo/.github/workflows"
  for i in $(seq 1 28); do echo "# Note $i" > "$repo/docs/notes/n-$i.md"; done
  for i in $(seq 1 4); do echo "echo $i" > "$repo/src/mod-$i.sh"; done
  mkdir -p "$repo/pkg/scripts" "$repo/src/spec"
  echo "echo prod" > "$repo/pkg/scripts/tool.sh"
  echo "echo domain" > "$repo/src/spec/schema.sh"
  for i in $(seq 1 25); do echo "echo t$i" > "$repo/tests/test_m_$i.sh"; done
  for i in $(seq 1 10); do echo "echo s$i" > "$repo/scripts/guard_$i.sh"; done
  for i in $(seq 1 5); do echo "-- mig $i" > "$repo/migrations/000$i.sql"; done
  echo "name: ci" > "$repo/.github/workflows/ci.yml"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "PRODUCT_FILE_COUNT=7" "nested pkg/scripts and src/spec must stay product files"
  assert_contains "$out" "TEST_TOOLING_FILE_COUNT=42" "tests, root scripts/migrations, and .github should count as test/tooling files"
  assert_contains "$out" "SHAPE_SIZE_FLAGS=docs-exceed-code" "bloated tests/scripts must not mask docs-exceed-code"
  assert_contains "$out" "EXECUTABLE_SHAPE=OVERGROWN" "governance exceeding product files must report OVERGROWN"
}

case_openspec_doc_sizing_and_total_lines_budget() {
  local repo="$TMP_ROOT/openspec-sizing" out i
  cp -R "$FIXTURES_DIR/small-layout" "$repo"
  mkdir -p "$repo/openspec/specs/big"
  {
    echo "# Big Spec"
    echo "## Purpose"
    echo "Testing openspec oversized doc detection."
    echo "## Requirements"
    for i in $(seq 1 520); do echo "Line $i of specification prose."; done
  } > "$repo/openspec/specs/big/spec.md"

  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "SHAPE_SIZE_FLAGS=oversized-doc" "oversized openspec doc must trip oversized-doc"
  assert_contains "$out" "Governance files by directory:" "scan must print per-directory governance counts"
  assert_contains "$out" "Top 10 longest governance docs:" "scan must print top 10 longest governance docs"
  assert_contains "$out" "openspec/specs/big/spec.md" "oversized openspec doc must appear in top 10 list"

  # Splitting into many <500-line files clears oversized-doc but must trip governance-lines (>10000).
  rm -f "$repo/openspec/specs/big/spec.md"
  mkdir -p "$repo/docs/split" "$repo/src"
  for i in $(seq 1 35); do echo "echo $i" > "$repo/src/p-$i.sh"; done
  for i in $(seq 1 25); do
    awk 'BEGIN { for (j = 1; j <= 420; j++) print "split line " j }' > "$repo/docs/split/part-$i.md"
  done
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_not_contains "$out" "oversized-doc" "all docs under 500 lines should clear oversized-doc"
  assert_contains "$out" "SHAPE_SIZE_FLAGS=governance-lines" "splitting a giant corpus into <500-line files must still trip governance-lines"
  assert_contains "$out" "EXECUTABLE_SHAPE=OVERGROWN" "exceeding total governance lines must report OVERGROWN"
}

case_stale_changes_and_git_telemetry() {
  local repo="$TMP_ROOT/stale-changes" out i old_date
  cp -R "$FIXTURES_DIR/small-layout" "$repo"
  for i in $(seq 1 6); do
    mkdir -p "$repo/openspec/changes/chg-$i/specs/c$i"
    printf '# Change %s\n' "$i" > "$repo/openspec/changes/chg-$i/specs/c$i/spec.md"
  done
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "ACTIVE_CHANGE_COUNT=6" "active change count should be 6"
  assert_contains "$out" "SHAPE_SIZE_FLAGS=stale-changes" "more than 5 active changes must trip stale-changes"

  # Isolated git repo: one change created >30d ago and touched today must still flag stale-changes;
  # apparatus commit pct must distinguish product+test commits from pure-apparatus commits.
  local grepo="$TMP_ROOT/git-telemetry"
  cp -R "$FIXTURES_DIR/small-layout" "$grepo"
  mkdir -p "$grepo/openspec/changes/dark-rfc/specs/dark"
  printf '# Dark RFC\n' > "$grepo/openspec/changes/dark-rfc/specs/dark/spec.md"
  git -C "$grepo" init -q
  git -C "$grepo" config user.name "Test"
  git -C "$grepo" config user.email "test@example.com"
  old_date="$(date -u -d '45 days ago' +%Y-%m-%dT12:00:00Z 2>/dev/null || date -u -v-45d +%Y-%m-%dT12:00:00Z)"
  git -C "$grepo" add .
  GIT_AUTHOR_DATE="$old_date" GIT_COMMITTER_DATE="$old_date" git -C "$grepo" commit -q -m "initial with dark change and product code"
  # Polish the dark change today: earliest commit is still 45d ago, AND this commit is apparatus-only.
  printf '\nPolished again today.\n' >> "$grepo/openspec/changes/dark-rfc/specs/dark/spec.md"
  git -C "$grepo" add .
  git -C "$grepo" commit -q -m "docs: polish dark change"

  out="$(bash "$SCAN_SCRIPT" --telemetry "$grepo")"
  assert_contains "$out" "STALE_CHANGE_COUNT=1" "unarchived change >30d old must count as stale even if polished today"
  assert_contains "$out" "SHAPE_SIZE_FLAGS=stale-changes" "stale active change must trip stale-changes"
  assert_contains "$out" "APPARATUS_COMMIT_PCT_100=50" "1 apparatus-only commit out of 2 must report 50%"
  assert_contains "$out" "OPEN_EPIC_COUNT=unknown" "--telemetry without .beads must degrade cleanly to unknown"
  assert_contains "$out" "STALE_PR_COUNT=unknown" "--telemetry without GitHub remote must degrade cleanly to unknown"

  # Reused change slug: removing dark-rfc and recreating it fresh today must NOT inherit the 45d-old commit.
  git -C "$grepo" rm -qr openspec/changes/dark-rfc
  git -C "$grepo" commit -q -m "archive old dark-rfc"
  mkdir -p "$grepo/openspec/changes/dark-rfc/specs/dark"
  printf '# Fresh Change\n' > "$grepo/openspec/changes/dark-rfc/specs/dark/spec.md"
  git -C "$grepo" add openspec/changes/dark-rfc
  git -C "$grepo" commit -q -m "add fresh dark-rfc"
  # Dotfile-only commit (.gitignore) must count as apparatus, not product.
  printf '*.tmp\n' > "$grepo/.gitignore"
  git -C "$grepo" add .gitignore
  git -C "$grepo" commit -q -m "chore: gitignore"
  out="$(bash "$SCAN_SCRIPT" "$grepo")"
  assert_contains "$out" "STALE_CHANGE_COUNT=0" "reused change slug recreated today must not inherit archived slug age"
  assert_contains "$out" "APPARATUS_COMMIT_PCT_100=80" "4 apparatus/dotfile commits out of 5 must report 80%"
  assert_contains "$out" "DRAG_FLAGS=none" "fewer than 20 sampled commits must not trip apparatus-tax"
}

case_drag_flags_and_stale_change_truncation() {
  local grepo="$TMP_ROOT/drag-and-trunc" out i old_date
  cp -R "$FIXTURES_DIR/small-layout" "$grepo"
  git -C "$grepo" init -q
  git -C "$grepo" config user.name "Test"
  git -C "$grepo" config user.email "test@example.com"
  old_date="$(date -u -d '45 days ago' +%Y-%m-%dT12:00:00Z 2>/dev/null || date -u -v-45d +%Y-%m-%dT12:00:00Z)"
  for i in $(seq -w 1 12); do
    mkdir -p "$grepo/openspec/changes/old-$i/specs/c$i"
    printf '# Old %s\n' "$i" > "$grepo/openspec/changes/old-$i/specs/c$i/spec.md"
  done
  git -C "$grepo" add .
  GIT_AUTHOR_DATE="$old_date" GIT_COMMITTER_DATE="$old_date" git -C "$grepo" commit -q -m "seed 12 old changes"
  # 9 more product commits + 10 apparatus-only commits = 20 non-merge commits (50% apparatus > 35%).
  for i in $(seq 1 9); do
    printf '# p%s\n' "$i" >> "$grepo/src/greet.sh"
    git -C "$grepo" add src/greet.sh
    git -C "$grepo" commit -q -m "feat: product $i"
  done
  for i in $(seq 1 10); do
    printf '# a%s\n' "$i" >> "$grepo/tests/test_greet.sh"
    git -C "$grepo" add tests/test_greet.sh
    git -C "$grepo" commit -q -m "test: apparatus $i"
  done

  out="$(bash "$SCAN_SCRIPT" "$grepo")"
  assert_contains "$out" "STALE_CHANGE_COUNT=12" "all 12 old active changes should be counted"
  assert_contains "$out" "(+2 more)" "inline stale-change list should cap at 10 names and show (+N more)"
  assert_not_contains "$out" "old-11," "stale-change names past 10 must not flood the summary line"
  assert_contains "$out" "APPARATUS_COMMIT_PCT_100=50" "10 apparatus commits out of 20 should report 50%"
  assert_contains "$out" "DRAG_FLAGS=apparatus-tax" "50% apparatus commits over 20 commits must trip apparatus-tax"
}

case_maturity_tier_parsed_and_comment_ignored() {
  local repo="$TMP_ROOT/maturity-tier" out
  bash "$INIT_SCRIPT" "$repo" --tools=claude >/dev/null
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "MATURITY_TIER=undeclared" "scaffolded HTML comment must not match as a declared maturity tier"

  printf '\nMaturity tier: personal-homelab (not regulated-enterprise)\n' >> "$repo/about/heart-and-soul/vision.md"
  out="$(bash "$SCAN_SCRIPT" "$repo")"
  assert_contains "$out" "MATURITY_TIER=personal-homelab" "first declared maturity tier must win when prose mentions another tier"
}

run_case "default scaffold is the minimal shape" case_default_scaffold_is_minimal
run_case "small project with cited specs is executable" case_small_project_is_executable
run_case "uncited requirements are unproven" case_uncited_requirements_are_unproven
run_case "over-governed project is overgrown" case_overgoverned_project_is_overgrown
run_case "test and tooling files cannot hide docs-exceed-code" case_test_tooling_cannot_hide_docs_exceed_code
run_case "openspec doc sizing and total governance lines budget" case_openspec_doc_sizing_and_total_lines_budget
run_case "stale changes and local git plus optional telemetry" case_stale_changes_and_git_telemetry
run_case "drag flags and inline stale-change truncation" case_drag_flags_and_stale_change_truncation
run_case "maturity tier parsed from vision and scaffold comment ignored" case_maturity_tier_parsed_and_comment_ignored
run_case "scaffold installs the doctrine superskill" case_fresh_scaffold_installs_doctrine_superskill
run_case "legacy pillar skills are flagged for consolidation" case_legacy_pillar_skills_flagged_for_consolidation
run_case "doctrine router must link every pillar subskill" case_doctrine_router_must_link_every_subskill
run_case "fresh scaffold is not mature" case_fresh_scaffold_not_mature
run_case "unsupported frontmatter keys are rejected" case_invalid_frontmatter_rejected
run_case "invalid local skills cannot satisfy maturity" case_invalid_skill_cannot_satisfy_maturity
run_case "misnamed local skills cannot satisfy maturity" case_misnamed_skill_cannot_satisfy_maturity
run_case "duplicate skill names cannot satisfy maturity" case_duplicate_skill_name_cannot_satisfy_maturity
run_case "duplicate skill descriptions cannot satisfy maturity" case_duplicate_skill_description_cannot_satisfy_maturity
run_case "non-scalar skill descriptions cannot satisfy maturity" case_nonscalar_skill_description_cannot_satisfy_maturity
run_case "adversarial YAML frontmatter cannot satisfy maturity" case_adversarial_yaml_frontmatter_cannot_satisfy_maturity
run_case "invalid YAML and unsupported metadata cannot satisfy maturity" case_invalid_frontmatter_cannot_satisfy_maturity
run_case "unavailable YAML validation cannot satisfy maturity" case_yaml_validator_unavailable_cannot_satisfy_maturity
run_case "canonical YAML string forms can satisfy maturity" case_canonical_yaml_strings_can_satisfy_maturity
run_case "fully authored repo is mature" case_authored_repo_can_be_mature
run_case "four pillars without craft-and-care is not mature" case_four_pillars_without_craft_not_mature
run_case "syzygy canon is detected and guarded" case_syzygy_canon_detected
run_case "syzygy doctrine rules and decisions layer resolve" case_syzygy_doctrine_rules_and_decisions
run_case "numbered principle headings count as doctrine rules" case_numbered_heading_doctrine_rules
run_case "numbered headings outside doctrine rules do not count" case_numbered_heading_outside_doctrine_rules
run_case "legacy layout is detected conservatively" case_legacy_layout_detected
run_case "html comments do not trigger scaffold classification" case_html_comments_do_not_trigger_scaffold
run_case "ARCHITECTURE.md does not double-count topology" case_architecture_file_does_not_double_count_topology
run_case "review-only docs do not create design pillar" case_reviews_only_do_not_create_design_pillar
run_case "Property Agent active specs ignore archive history" case_property_agent_active_specs_ignore_archive
run_case "template angle brackets remain scaffolded" case_template_angle_brackets_remain_scaffolded

echo "PASS: $pass_count project-shape self-test cases"
