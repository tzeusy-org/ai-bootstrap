# Full Compaction Playbook (4 Axes + Spec Challenge + Friction Check)

Loaded only during a **full compaction pass** (`compact --full`, milestone
close, or `COMPACTION DUE`; see [`../SKILL.md`](../SKILL.md)). Runs inline by
default; the sole extra subagent here is the independent Zero-Based Spec
Challenge (cap: 1 fresh-context subagent here, plus `user-questionnaire`'s
reviewer). Calibrate rent checks against `MATURITY_TIER` via
[`../../project-shape/references/maturity-rubric.md`](../../project-shape/references/maturity-rubric.md)
(→ Maturity Tiers).

## Axis 2 — Apparatus & CI Tax

1. **Commit share & file ratio:** read `APPARATUS_COMMIT_PCT_100` and
   `TEST_TOOLING_FILE_COUNT` vs `PRODUCT_FILE_COUNT` from `shape-scan.sh
   --telemetry`.
2. **Custom guard & baseline census:** list custom guard scripts, static AST
   checks, doc/prose linters, and baseline ratchets under `scripts/`, `tests/`,
   and `.github/workflows/`.
3. **CI p50/p90 wall-time:** when `gh` is available and authenticated, compute
   per-workflow completed-run duration on the default branch in one call:
   ```bash
   BRANCH="$(cd "$REPO_ROOT" && gh repo view --json defaultBranchRef -q .defaultBranchRef.name)"
   (cd "$REPO_ROOT" && gh run list --branch "$BRANCH" --status completed --limit 30 \
     --json workflowName,conclusion,startedAt,updatedAt \
     --jq '[.[] | select((.startedAt // "") != "" and (.updatedAt // "") != "" and ((.startedAt | startswith("0001-")) | not))
       | {wf: .workflowName, c: .conclusion, s: ((.updatedAt | fromdateiso8601) - (.startedAt | fromdateiso8601))}
       | select(.s >= 0)]
       | group_by(.wf)
       | map({wf: .[0].wf, n: length, pass: ([.[] | select(.c=="success")] | length),
              p50: (map(.s) | sort | .[((length - 1) * 0.5 | floor)]),
              p90: (map(.s) | sort | .[((length - 1) * 0.9 | ceil)])})')
   ```
   Without `gh`, record `**[Unknown]** — gh unavailable`.

Apply the Rent Check to each custom guard, self-healing QA layer, or heavy lane:
- Self-referential prose/citation/AST-census guards charging maintenance commits
  without preventing real regressions → Cut Sheet (delete guard + coupled
  rule/baseline together).
- Redundant test suites or post-refactor code residue → record measured tax and
  hand deep condensation/deletion to `/th-engineering`
  (`test-rigor/references/suite-discipline.md` or `cruft-cleanup`).

## Axis 3 — Dark-Code & Active-Change TTL (>30 Days)

Dark architecture behind flags or unarchived `openspec/changes/` compounds
rebase, test, and cognitive tax.

1. Read `STALE_CHANGE_COUNT` and named dirs from `shape-scan.sh` (shallow
   clones report `unknown` — inspect `git log` or creation dates explicitly).
2. Scan config/flag registries, open RFCs, and `git log` creation dates for
   feature-flagged or unshipped subsystems >30 days old without cutover.
3. Run **one** batch query for live beads (`bd -C "$REPO_ROOT" list --status
   open,in_progress,blocked --brief --json --limit 0 | jq -c '(if type=="object"
   and (.data|type=="array") then .data else . end) | [.[]|{id,status,spec_id,parent,title}]'`)
   and match target change slugs/subsystem names as substrings of `spec_id` or
   `title` (for single-target deep checks, add `bd -C "$REPO_ROOT" search
   --status open,in_progress,blocked --desc-contains <slug> --json --limit 50`)
   so affected beads enter the Cut Sheet blast radius.
4. Queue >30d dark changes/subsystems on the Cut Sheet (grouped by subsystem
   when numerous, per [`cut-sheet-protocol.md`](cut-sheet-protocol.md)) with
   forced **`Archive/sync` (if already shipped), `Ship now` (next sprint),
   `Kill now` (delete change/flag/dark code/tests + close orphaned beads), or
   `Dated exception` (named blocker + review date)**. Never offer "keep
   polishing behind the flag".

## Axis 4 — Backlog & PR Eviction

`beads-cleanup` reconciles crashed claims and orphaned worktrees; this axis
evicts backlog entropy. Every stale epic, open-bead cluster, and open-PR
closure requires owner approval on the Cut Sheet (never close silently).

1. **Live-actor check first:** when `[ -d "$REPO_ROOT/.beads" ]`, run
   `uv run <th-projects>/subskills/beads-cleanup/scripts/cleanup_scan.py --repo-root "$REPO_ROOT"`
   and exclude anything held by a live sprint/peer. Route crashed claims or
   PR-review bookkeeping to `beads-cleanup` / `beads-sprint`, not here.
2. **Open epics vs tier cap:** compare `OPEN_EPIC_COUNT` against
   `maturity-rubric.md` → Maturity Tiers. Inspect compactly (unwrapping both
   array and `BD_JSON_ENVELOPE=1` outputs):
   ```bash
   bd -C "$REPO_ROOT" list --type epic --status open,in_progress,blocked --brief --json --limit 100 \
     | jq -c '(if type == "object" and (.data | type == "array") then .data else . end)
       | [.[] | {id, title, status, assignee, updated_at}]'
   ```
3. **Untouched open/blocked beads (>45d):** compute `STALE_DATE` (45d ago,
   `YYYY-MM-DD`) and group by parent/theme:
   ```bash
   bd -C "$REPO_ROOT" list --status open,blocked --updated-before "$STALE_DATE" --brief --json --limit 200 \
     | jq -c '(if type == "object" and (.data | type == "array") then .data else . end)
       | [.[] | {id, parent, title, status, type: .issue_type, updated_at}]'
   ```
4. **Stale open PRs (>14d):** run only when `STALE_PR_COUNT` is non-zero or
   `unknown` and `gh` is available (server-side search avoids truncating oldest
   PRs when >100 PRs are open, and `--jq` propagates `gh` errors):
   ```bash
   CUTOFF="$(date -u -d '14 days ago' +%Y-%m-%d 2>/dev/null || date -u -v-14d +%Y-%m-%d)"
   (cd "$REPO_ROOT" && gh pr list --state open --limit 100 \
     --search "updated:<$CUTOFF sort:updated-asc" \
     --json number,title,headRefName,updatedAt,author \
     --jq '[.[] | {number, title, branch: .headRefName, author: .author.login, updatedAt}]')
   ```
   Per `user-questionnaire/SKILL.md`, external `gh pr close` actions still
   require explicit owner confirmation at apply time; post a brief explanatory
   comment before closing each PR.

## Zero-Based Spec Challenge

Inverts `/th-engineering` `greenfield-parity` (which challenges code against
the spec) to test whether **specs and architecture themselves** belong at this
maturity tier.

1. **Un-anchored baseline:** dispatch **one** fresh-context subagent at the
   session's reasoning tier (`high` effort; justified by independence — reading
   `openspec/` anchors the reviewer to existing complexity). Give it **only**
   the project's doctrine `vision.md` (with `MATURITY_TIER`) and a 1-paragraph
   summary of active integrations, real users, and stored data — never
   `openspec/`, RFCs, or source code.
2. **Prompt:** ask for only the core invariants and minimal components this
   product actually needs for its vision and maturity tier (no minimum or
   target count; allow a clean match).
3. **Diff & price:** diff that baseline against live governance, specs, and
   subsystems. Measure 60-day commit/LOC/CI tax for every extra subsystem,
   isolation layer, daemon, or threat-model: record the real constraint
   justifying it, or send it to the Cut Sheet.
4. **Lite fallback** (no subagents): write the minimal baseline *before*
   opening `openspec/` or RFCs, labeled `[Self-challenged]`.

## In-Use Friction Check

Subtractive counterpart to `relentless-vision-pursuit`'s in-use audit: catches
**over-defensive UX defects** where local spec invariants pass tests while
making normal owner flows fail-closed, cluttered, or noisy.

1. Sample **3–5 primary owner/user flows** against the live app, API, CLI, or
   real DB rows (never fixtures alone).
2. Watch for normal flows failing closed unexpectedly, stacked warning/retention
   banners, internal/audit tabs in primary nav, or guards forcing workarounds.
3. Tag each hit `over-defensive invariant`, trace it to governing spec, guard,
   and code, and queue it on the Cut Sheet: retiring the over-defensive
   requirement + guard/code uses `spec-format.md`'s direct compaction
   retirement; modifying observable behavior on a surviving requirement routes
   through `../../project-feature-request/` (amendment/delta). Never propose
   another guard to work around a defensive defect.
4. **Non-runnable fallback:** if the product cannot run here, record
   `**[Unknown]** — product not runnable here` and continue; never substitute
   source reading and call it live use.

All Cut Sheet items follow Step 3 of [`../SKILL.md`](../SKILL.md#3-owner-gates-cut-sheet)
and [`cut-sheet-protocol.md`](cut-sheet-protocol.md).
