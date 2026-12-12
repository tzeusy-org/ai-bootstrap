# Project Shape Maturity Rubric

A mature shape is **executable**: its requirements are cited by tests, its
rules are held by checks, and it is no larger than the project needs. Prefer
conservative scoring; when signals disagree, score the lower state.

> **Maintenance contract**: this rubric is the human-readable spec that
> `scripts/shape-scan.sh` implements. When you change a threshold, budget,
> level boundary, or heuristic in the scanner, update the matching entry here
> in the same change (and re-run `scripts/self-test.sh`). If the two drift,
> the scanner is authoritative — fix this doc to match it.

## Executable Shape

`EXECUTABLE_SHAPE` is the score to act on. First match wins:

| Value | Meaning |
|-------|---------|
| `OVERGROWN` | A size budget is exceeded (`SHAPE_SIZE_FLAGS` names which). Run `../compact/` before adding anything. |
| `NONE` | No active requirements: nothing to execute yet. |
| `UNPROVEN` | Fewer than 80% of active v1 requirements are cited by a test or check. Treat as a compaction prompt first (delete stale/unneeded requirements on the Cut Sheet), not a quota for fabricating citation guards. |
| `EXECUTABLE` | At least 80% are cited and every size budget holds. |

The number of pillars does not enter this score. A one-page vision with a
few cited specs is `EXECUTABLE`; five authored pillars around a large decision
log are `OVERGROWN`.

### What is counted

- **Requirements** (`REQ_COUNT`): `### Requirement:` blocks in the active spec
  corpus, deduplicated by `ID:` (`REQ-…` IDs only). Requirements scoped `v1-reserved` or
  `post-v1`, and those under `REMOVED`/`RENAMED` delta headings, are left out.
  A requirement with no `ID:` counts and can never be cited.
- **Cited** (`REQ_TEST_CITED_COUNT`): the ID, in hyphen or underscore form,
  appears in a non-markdown file outside the governance roots: a test, a guard
  script, a CI check. This is a presence heuristic; `spec-trace-check.py --strict` stays
  the authoritative check and the one a project should gate on.
- **Rules enforced** (`RULE_ENFORCED_COUNT` of `RULE_COUNT`): doctrine rules
  carrying ``Enforced by: `<path>` `` where the path exists (capped at `RULE_COUNT`). Reported, not
  scored: most doctrine rules settle architectural or product decisions and need
  no script. Never write ceremonial prose/lint guards to raise this count.
- **Maturity tier** (`MATURITY_TIER`): optional declaration in `vision.md`
  (`personal-homelab | prototype | production-team | regulated-enterprise`, else
  `undeclared`). Calibrates compaction, zero-based spec challenges, and reviews
  so personal projects are never enterprise-framed.
- **Pillar triggers** (`PILLARS_WITHOUT_TRIGGER`): design-contract, topology
  and standards pillars whose `README.md` has no authored `Trigger:` line.
  Reported, not scored, so existing repos are not forced to migrate.

### Size budgets

Governance roots are `about/`, `.syzygy/`, `openspec/` and `docs/`. Non-hidden
files outside governance roots split into **product files** (`PRODUCT_FILE_COUNT`)
and **test/tooling files** (`TEST_TOOLING_FILE_COUNT`: root `scripts/`,
`migrations/`, `spec/`, any `tests?/`/`__tests__/`/`e2e/`/`fixtures?/`/`testdata/`/`alembic/versions/`,
test/spec-named files, plus `.github/`; nested `skills/*/scripts/` or `src/spec/`
stay product files); `CODE_FILE_COUNT`
remains the combined visible non-governance total for backwards compatibility.
Anything under an `archive/` directory is history, not live governance, and is
left out of every count. Budgets were set from scans of real repositories:

| Flag | Budget | Basis |
|------|--------|-------|
| `instruction-file` | Longest of `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` ≤ 300 lines | Keeps always-loaded session context tight |
| `oversized-doc` | Longest markdown file under `about/`, `.syzygy/`, `openspec/`, `docs/` ≤ 500 lines | Catches monolithic RFCs and specs (now including `openspec/`) |
| `governance-lines` | Total live governance markdown lines (`GOVERNANCE_TOTAL_LINES`) ≤ 10,000 | Prevents gaming `oversized-doc` by splitting one giant RFC/spec into many 450-line files |
| `docs-exceed-code` | More governance files than **product** files, once governance exceeds 25 files | Prevents bloated test/script suites from masking bloated governance; floor protects tiny repos |
| `stale-changes` | `ACTIVE_CHANGE_COUNT` ≤ 5 and `STALE_CHANGE_COUNT` = 0 (no unarchived `openspec/changes/<name>/` with earliest git commit > 30 days old) | Catches WIP stalls and dark architecture sitting unarchived for months |

The 80% citation threshold has **no passing exemplar**: every measured repo
scored below it. Treat it as provisional and never chase it with self-referential
citation or AST-census guards — delete stale requirements first, and cite live
behavior with real behavior tests only. A repo that keeps user documentation
under `docs/` or whose entire product lives in top-level `scripts/` can trip
`docs-exceed-code`; read the flag with that in mind.

### Optional telemetry & drag flags

- **Local git** (always emitted when `project-root` is the git repo top-level,
  so nested fixtures never inherit parent history): `STALE_CHANGE_COUNT` (age
  of each active change's current contiguous incarnation, or `unknown` on
  shallow clones; inline display caps at the first 10 names + `(+N more)`) and
  `APPARATUS_COMMIT_PCT_100` (% of last ≤100 non-merge commits touching zero
  product files — pure tests, guards, dotfiles/CI, root scripts, specs, or
  governance).
- **Tracker & PR (`--telemetry`)**: opt-in flag that runs bounded-timeout
  `bd` (15s) and `gh` (10s) queries to emit `OPEN_EPIC_COUNT` and
  `STALE_PR_COUNT` (open PRs untouched > 14 days), degrading to `unknown` when
  unavailable.
- **Drag flags (`DRAG_FLAGS`)**: reported separately from `SHAPE_SIZE_FLAGS` so
  `EXECUTABLE_SHAPE` stays purely governance-size and independent of
  `--telemetry`. Caller checkpoints (`../compact/references/cadence.md`,
  `../project-autopilot/scripts/checkpoint.py`) treat any non-`none` `DRAG_FLAGS`
  as a compaction signal alongside `OVERGROWN`:

| Drag flag | Trigger | Requires `--telemetry`? |
|-----------|---------|-------------------------|
| `apparatus-tax` | `APPARATUS_COMMIT_PCT_100 > 35` with ≥ 20 sampled non-merge commits | No (local git) |
| `epic-sprawl` | `OPEN_EPIC_COUNT` exceeds tier cap (`prototype` > 3, `personal-homelab` > 4, `production-team` / `undeclared` > 8; `regulated-enterprise` unflagged) | Yes (`bd`) |
| `stale-prs` | `STALE_PR_COUNT > 3` (or `100+`) | Yes (`gh`) |

- **Direct compaction lists**: every scan prints governance file counts grouped
  to depth-2 directories (top 15) and the top 10 longest governance docs so
  `../compact/` needs no ad-hoc shell commands.

### Maturity Tiers

Declare `Maturity tier: <tier>` in `about/heart-and-soul/vision.md`:

| Tier | Typical scale & posture | Open-epic soft cap |
|------|-------------------------|--------------------|
| `personal-homelab` | Single operator / private tailnet; reliability & backups, zero enterprise ceremony | ≤ 4 |
| `prototype` | Exploratory / pre-users; speed of learning over hardening | ≤ 3 |
| `production-team` | Multi-user or team-owned service; standard auth, CI, observability | ≤ 8 |
| `regulated-enterprise` | External compliance / multi-tenant isolation / audit obligations | project-defined |

## Presence Level (transition)

`SHAPE_LEVEL` and `MATURE_TRACEABILITY_GATE` are the earlier, presence-based
score. They are computed exactly as before and the keys above never change
them, so automation that gates on `SHAPE_LEVEL=MATURE` with
`MATURE_TRACEABILITY_GATE=PASS` keeps working. They reward pillar count, so
do not use them to decide whether to add a pillar. The new keys are advisory
until the owner decides when they gate and whether `SHAPE_LEVEL` retires.

| Level | Condition |
|-------|-----------|
| `UNSHAPED` | No pillar detected |
| `NASCENT` | Exactly one pillar |
| `STRUCTURED` | Two to four pillars |
| `SHAPED` | Five pillars, but scaffold markers remain, a valid navigator is missing or still a template, or the traceability gate fails |
| `MATURE` | Five authored pillars, five valid customized navigators, traceability gate passes |

A navigator counts only when it passes the scanner's fail-closed
YAML/frontmatter validation (valid YAML, unique string-valued `name` and
`description`, canonical metadata limits, `name` matching the pillar
directory).

`MATURE_TRACEABILITY_GATE=PASS` requires all of: at least one doctrine rule;
at least one authored RFC, each mentioning doctrine or principles; at least
one active spec, each with a `Source:` line and a scenario; at least one topology doc and one standards
doc cross-link another pillar.

## Heuristics

The scanner uses conservative text heuristics, not semantic parsing. False
negatives are preferable to flattering false positives.

- **Doctrine rules**: numbered list items or numbered headings inside an
  authored `vision.md` section named `Non-Negotiable Rules` or
  `Non-Negotiable Principles`; namespaced rule IDs are the fallback for
  alternate doctrine canons
- **RFC doctrine references**: mentions of doctrine, principles, `heart-and-soul`, or `vision.md`
- **Spec scenarios**: `Scenario:` sections or `WHEN/THEN` scenario bullets
- **Topology and standards cross-links**: mentions of RFCs, doctrine, specs, or pillar names

The active spec corpus is `openspec/specs/**/spec.md` plus specs under direct
children of `openspec/changes/`. It excludes `openspec/changes/archive/`.

## Machine-Checkable Keys

Every scan ends with stable `KEY=value` lines:

- `SHAPE_LEVEL`, `MATURE_TRACEABILITY_GATE`, `DOCTRINE_LAYOUT`, `MATURITY_TIER`
- `ACTIVE_CHANGE_COUNT`, `STALE_CHANGE_COUNT`, `ACTIVE_SPEC_COUNT`,
  `ACTIVE_SPEC_SOURCE_COUNT`, `ACTIVE_SPEC_SCENARIO_COUNT` (active corpus only)
- `EXECUTABLE_SHAPE`, `SHAPE_SIZE_FLAGS` (`none` or a comma list), `DRAG_FLAGS` (`none` or a comma list)
- `REQ_COUNT`, `REQ_TEST_CITED_COUNT`, `RULE_COUNT`, `RULE_ENFORCED_COUNT`
- `INSTRUCTION_FILE_LINES`, `GOVERNANCE_FILE_COUNT`, `CODE_FILE_COUNT`,
  `PRODUCT_FILE_COUNT`, `TEST_TOOLING_FILE_COUNT`,
  `GOVERNANCE_DOC_MAX_LINES`, `GOVERNANCE_TOTAL_LINES`, `PILLARS_WITHOUT_TRIGGER`
- `APPARATUS_COMMIT_PCT_100` (when scanned at a git repo top-level)
- `OPEN_EPIC_COUNT`, `STALE_PR_COUNT` (when invoked with `--telemetry`)
