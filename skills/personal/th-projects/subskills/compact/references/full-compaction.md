# Full Compaction Playbook (4 Axes + Spec Challenge + Friction Check)

Load this reference during a **full compaction pass** (milestone close,
`COMPACTION DUE` pause from `beads-sprint` or `relentless-vision-pursuit`, or
explicit `compact --full`). Governance-only `OVERGROWN` trims stay in
[`../SKILL.md`](../SKILL.md).

Calibrate every rent-check judgment against `MATURITY_TIER` from
`shape-scan.sh` (`personal-homelab | prototype | production-team |
regulated-enterprise`; table in
[`../../project-shape/references/maturity-rubric.md`](../../project-shape/references/maturity-rubric.md)).
If `undeclared`, infer from `vision.md` and note `[Inferred]` — recommend
declaring it on the Cut Sheet.

## Axis 2 — Apparatus & CI Tax

Measure maintenance drag outside product code:

1. **Commit share & file ratio:** read `APPARATUS_COMMIT_PCT_100` (non-merge
   commits touching zero product files) and `TEST_TOOLING_FILE_COUNT` vs
   `PRODUCT_FILE_COUNT` from `shape-scan.sh --telemetry`.
2. **Custom guard & baseline census:** list custom guard scripts, static AST
   checks, doc/prose linters, and baseline ratchet files under `scripts/`,
   `tests/`, and `.github/workflows/`.
3. **CI p90 wall-time:** when `gh` is available and authenticated, sample recent
   runs on the default branch (bounded, pre-projected):
   ```bash
   gh run list --limit 30 --json name,conclusion,startedAt,updatedAt \
     --jq '[.[] | select(.startedAt != null and .updatedAt != null) | {name, conclusion, sec: ((.updatedAt | fromdateiso8601) - (.startedAt | fromdateiso8601))}]'
   ```
   Compute median and p90 duration per workflow. Without `gh`, record
   `[Unknown — gh unavailable]`.

Apply the Rent Check to each custom guard, self-healing QA layer, or heavy test
lane:
- Self-referential prose/citation/AST-census guards that charged maintenance
  commits without catching real user regressions → propose deleting the guard
  (and any rule/baseline coupled to it) on the Cut Sheet.
- Broad redundant test suites or post-refactor code residue → report measured
  tax and hand deep condensation/deletion to `/th-engineering`
  (`test-rigor/references/suite-discipline.md` or `cruft-cleanup`).

## Axis 3 — Dark-Code & Active-Change TTL (>30 Days)

Dark architecture that sits behind flags or in unarchived `openspec/changes/`
for months compounds rebase, test, and cognitive tax.

1. Read `STALE_CHANGE_COUNT` and named stale directories from `shape-scan.sh`.
2. Scan for long-lived feature flags, unshipped RFCs, or dormant subsystems
   older than 30 days without cutover (check config/flag registries, `git log`
   creation dates, and open RFCs).
3. Every dark subsystem or active change >30 days old goes on the owner Cut
   Sheet as a **forced `SHIP-NOW OR KILL`** decision:
   - **Ship now** — prioritize cutover in the next sprint and archive the change.
   - **Kill now** — delete the active change directory, flag, dark code, and
     dark-only tests/guards in one commit.
   - **Dated exception** — only with an explicit blocker and new review date.
   Never offer "keep polishing behind the flag".

## Axis 4 — Backlog & PR Eviction

`beads-cleanup` reconciles crashed claims and orphaned worktrees; this axis
evicts accumulated backlog entropy.

1. **Open epics above cap:** compare `OPEN_EPIC_COUNT` against the tier soft
   cap (`personal-homelab` ≤4, `prototype` ≤3, `production-team` ≤8). Inspect
   open epics with:
   ```bash
   bd -C <repo-root> list --type epic --status open,in_progress,blocked --brief --json --limit 0 \
     | jq '[.[] | {id, title, status, assignee, updated_at}]'
   ```
2. **Untouched beads (>45 days):** list open/blocked beads untouched for >45
   days (`bd -C <repo-root> stale --days 45 --json` or filter `updated_at`),
   grouped by epic/theme rather than listing hundreds individually.
3. **Stale open PRs (>14 days):** when `gh` is available:
   ```bash
   gh pr list --state open --limit 100 --json number,title,headRefName,updatedAt,author \
     | jq '[.[] | {number, title, branch: .headRefName, author: .author.login, updatedAt}]'
   ```

**Safety boundaries:**
- Never evict a bead or epic held by a live sprint/peer (verify against live
  registrations / `beads-cleanup` first).
- Never silently close open epics, feature-bearing beads, or human-authored PRs
  — put clustered close/defer recommendations on the Cut Sheet.
- After owner approval to close a PR, post a brief explanatory comment before
  `gh pr close`.

## Zero-Based Spec Challenge

Inverts `/th-engineering` `greenfield-parity` (which challenges code against an
existing spec) to challenge whether the **specs and architecture themselves**
belong at this maturity tier.

1. **Un-anchored baseline:** dispatch **one** fresh-context subagent
   (justified by independence — an agent that already read `openspec/` and RFCs
   rationalizes existing complexity). Give it **only**:
   - `about/heart-and-soul/vision.md` (including `MATURITY_TIER`), and
   - a 1-paragraph summary of active integrations, real users, and stored data.
   Do **not** pass `openspec/`, `about/legends-and-lore/`, or source code.
2. **Prompt:** ask what 5–8 core invariants and minimal components this product
   actually needs for its vision and maturity tier. Allow a clean match; do not
   force fabricated cuts.
3. **Diff & price:** in the orchestrator, diff that baseline against live
   governance, specs, and subsystems. Every over-built subsystem, isolation
   tier, daemon, or threat-model absent from the baseline gets its measured
   60-day commit/LOC/CI tax: either record the real constraint justifying it, or
   place it on the owner Cut Sheet.
4. **Lite fallback** (no subagent facility): write the 5–8 invariant baseline
   *before* reading `openspec/` or RFCs, labeled `[Self-challenged]`.

## In-Use Friction Check

Catches **over-defensive UX defects** where local spec invariants pass tests
while making real owner flows painful, noisy, or fail-closed. Unlike
`relentless-vision-pursuit`'s in-use audit (which looks for missing capabilities
to *add*), this check is strictly subtractive.

1. Sample **3–5 primary owner/user flows** against the live app, API, CLI, or
   real DB rows (never fixtures alone).
2. Watch for: normal flows failing closed unexpectedly, stacked read-only or
   retention warning banners, internal/audit surfaces cluttering primary nav,
   or strict guards forcing manual workarounds.
3. For each hit: tag `over-defensive invariant`, trace it to the governing spec
   requirement, guard, and code, and queue a **spec relaxation + guard/code
   removal** item on the owner Cut Sheet. Never propose another guard to work
   around a defensive defect.
4. **Non-runnable fallback:** if the product cannot be run in this environment,
   record `In-Use Friction Check: [Unknown — product not runnable here]` and
   continue. Never substitute static source reading and call it live use.

## Cut Sheet Contract (user-questionnaire)

Batch all owner-gated cuts from Steps 3–4 and the sections above into one
[`../../user-questionnaire/SKILL.md`](../../user-questionnaire/SKILL.md) packet
(default `~/.tmp/user-questionnaire/<repo>-<date>-compact/packet.md`):

- Each item states: measured cost (LOC, 60-day commits, CI impact, or live
  friction evidence), exact blast radius (spec `REQ-` IDs + code paths +
  citing tests/guards removed together), and 2–3 distinct options (e.g.
  `Delete spec + code + guard in one commit` / `Relax spec to minimal rule` /
  `Keep with named constraint`; for dark code: `Kill now` / `Ship next sprint` /
  `Dated exception`).
- Run `user-questionnaire`'s independent adversarial review and
  `validate_questionnaire.py --require-review-ready`, publish with
  `questionnaire_web.py serve`, and end the compaction report with
  `QUESTIONNAIRE_URL=`.
- When ingested with `Agreed` + `apply_now: true`, `compact` is the canonical
  owning workflow for executing approved requirement/guard/dark-code cuts and
  backlog evictions (recording retired `REQ-` IDs in the commit message).
