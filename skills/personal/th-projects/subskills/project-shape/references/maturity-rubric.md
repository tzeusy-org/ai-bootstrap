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
| `UNPROVEN` | Fewer than 80% of active v1 requirements are cited by a test or check. |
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
  scored: some doctrine rules settle decisions and no check can hold them.
- **Pillar triggers** (`PILLARS_WITHOUT_TRIGGER`): design-contract, topology
  and standards pillars whose `README.md` has no authored `Trigger:` line.
  Reported, not scored, so existing repos are not forced to migrate.

### Size budgets

Governance roots are `about/`, `.syzygy/`, `openspec/` and `docs/`; every
other non-hidden file counts as code. Anything under an `archive/` directory
is history, not live governance, and is left out of every count. Budgets were set from scans of four
real repositories, two small and two over-governed:

| Flag | Budget | Basis |
|------|--------|-------|
| `instruction-file` | Longest of `AGENTS.md`, `CLAUDE.md`, `GEMINI.md` ≤ 300 lines | Every repo but the most over-governed sat under the budget; that one was more than twice it |
| `oversized-doc` | Longest markdown file under `about/`, `.syzygy/`, `docs/` ≤ 500 lines | The small repos stayed under it; both over-governed repos had files several times longer |
| `docs-exceed-code` | More governance files than code files, once governance exceeds 25 files | The small repos had many times more code files than governance files; the floor keeps a tiny project from tripping on a handful of files |

The 80% citation threshold has **no passing exemplar**: every measured repo
scored below it. Treat it as provisional until a project that works well is
measured against it. A repo that keeps user documentation under `docs/` can
trip `docs-exceed-code`; read the flag with that in mind.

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

- `SHAPE_LEVEL`, `MATURE_TRACEABILITY_GATE`, `DOCTRINE_LAYOUT`
- `ACTIVE_CHANGE_COUNT`, `ACTIVE_SPEC_COUNT`, `ACTIVE_SPEC_SOURCE_COUNT`,
  `ACTIVE_SPEC_SCENARIO_COUNT` (active corpus only)
- `EXECUTABLE_SHAPE`, `SHAPE_SIZE_FLAGS` (`none` or a comma list)
- `REQ_COUNT`, `REQ_TEST_CITED_COUNT`, `RULE_COUNT`, `RULE_ENFORCED_COUNT`
- `INSTRUCTION_FILE_LINES`, `GOVERNANCE_FILE_COUNT`, `CODE_FILE_COUNT`,
  `GOVERNANCE_DOC_MAX_LINES`, `PILLARS_WITHOUT_TRIGGER`
