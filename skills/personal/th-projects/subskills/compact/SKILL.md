---
name: compact
description: >
  Use for recurring subtraction over a project's governance and apparatus:
  measure shape and tax, apply dead-weight and rent-check tests, delete dead
  governance directly, and send low-rent specs/guards, dark code (>30d TTL),
  stale epics/PRs, over-built architecture, and over-defensive UX invariants to
  an owner Cut Sheet. Triggers: "compact this project", "compact --full", "run
  the curation round", "prune the governance", "the scan says OVERGROWN",
  "AGENTS.md is too long", "what docs can we delete", "too many stale epics",
  "apparatus tax is too high", "COMPACTION DUE".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5.2
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-11"
compatibility: >
  Needs repo-root access, git, and sibling project-shape's shape-scan.sh
  (bash; uv for navigator validation). Optional --telemetry queries use bd and
  gh (degrading to unknown when absent). Full compaction's In-Use Friction Check
  wants a runnable product or live DB; when absent, record [Unknown].
---

# Compact

Projects grow by default: every audit, guard, dark RFC, and epic adds drag and
nothing removes it. This pass is the subtraction half of
[`../project-shape/SKILL.md`](../project-shape/SKILL.md) and uses its scanner,
maturity tiers, and budgets without restating them.

**Two modes:**
- **Governance pass (default)** — fast subtraction over pillar docs, specs,
  instruction files, ledgers, review records, and stale active changes when
  `OVERGROWN` or asked to trim docs.
- **Full compaction pass (`compact --full` / periodic)** — at milestone close,
  or when `beads-sprint` / `relentless-vision-pursuit` pauses with `COMPACTION
  DUE`. Load [`references/full-compaction.md`](references/full-compaction.md)
  to also measure and cut Apparatus & CI tax, Dark-code TTL, Backlog & PR
  eviction, Zero-Based Spec Challenge, and In-Use Friction Check.

**Not for:** crashed worker claims, orphaned worktrees, or PR-review bookkeeping
(`../beads-cleanup/`); leaf wrappers left by one refactor (`/th-engineering`
`cruft-cleanup`); machine-wide agent memory, skills, or transcripts
(`/th-tooling`); adding a missing pillar (`../project-shape/`).

## When to run

- At milestone close, or when `beads-sprint` / `relentless-vision-pursuit`
  stops with `COMPACTION DUE` (full pass).
- Whenever `shape-scan.sh` reports `EXECUTABLE_SHAPE=OVERGROWN` (governance
  pass, or full pass when `stale-changes` or high apparatus tax appears).
- When agents visibly spend longer reading governance or servicing CI/guards
  than changing product code.

One pass per run. Stop when no size flag remains, or when everything left sits
on the owner Cut Sheet. Do not loop to polish.

## The test (dead weight + rent check)

Evaluate every governance document, requirement, rule, guard, and dark surface
against two gates:

1. **Dead weight (mechanical):** Does anything depend on it? If nothing checks,
   tests, or decides from it, delete it directly. "It records what happened" is
   not a yes — live governance is present tense, and history belongs in git or
   `about/archive/` (which the scan skips and agents ignore unless asked).
2. **Rent check (value vs cost):** Even if a test, check, or guard cites it —
   what real user or system failure does it prevent, what maintenance tax did
   it charge in the last 60 days, and would a zero-based build for the
   project's declared `MATURITY_TIER` include it?

Distinguish **real behavior tests** (pinning live user/system behavior at a real
seam) from **self-referential governance, prose, or AST-census guards** (guards
whose only job is enforcing spec/doc ceremony). A guard citing a bloated rule
does not make it untouchable — propose deleting the rule, its code, and its
citing guard **together** on the owner Cut Sheet.

## Procedure

### 1. Measure

```bash
bash ../project-shape/scripts/shape-scan.sh --telemetry <repo-root>
```

Keep `## Executability and Size` and the Machine Check keys as the **before**
numbers (`GOVERNANCE_TOTAL_LINES`, `PRODUCT_FILE_COUNT`,
`TEST_TOOLING_FILE_COUNT`, `STALE_CHANGE_COUNT`, `MATURITY_TIER`,
`APPARATUS_COMMIT_PCT_100`, `OPEN_EPIC_COUNT`, `STALE_PR_COUNT`). The scan
prints per-directory governance counts and the top 10 longest governance docs
directly — do not invent ad-hoc shell scans. Interpret thresholds with
[`../project-shape/references/maturity-rubric.md`](../project-shape/references/maturity-rubric.md)
only when a figure is unclear.

### 2. Find the source

Deleting output without fixing what produces it buys one quiet month. For each
size flag, fast-growing directory, or apparatus hotspot, name the rule,
template, guard, or workflow producing it. Fix the source in the same run.

### 3. Classify

Every candidate ends as **keep** (name the failure it prevents or decision it
enables), **merge**, **delete directly**, or **Cut Sheet** (owner-gated cut).

| Candidate | Default |
|-----------|---------|
| Review-round files and evidence with resolved findings | Delete directly (archive only if owner wants readable) |
| Decision records in the live tree | Move to `about/archive/` or delete (git keeps them) |
| Resolved open-item ledger entries | Remove entry directly (parked/rejected ideas stand) |
| Superseded rule or RFC | Remove old one; no tombstone |
| Dated "Update:" or "decided X, now Y" prose in a live doc | Rewrite in place to present tense |
| Instruction-file text agents do not need before acting | Move behind a pointer, or delete |
| Same rule stated in two places | Keep one; point the other at it |
| Requirement no test cites (>30 days old, not actively in flight) | Batch for removal on owner Cut Sheet; add a real behavior test only if live behavior depends on it |
| Cited requirement, rule, or self-referential guard failing the rent check | Batch rule + coupled code + citing guard together on owner Cut Sheet |
| Active `openspec/changes/` dir or dark feature-flagged subsystem >30 days without cutover | Forced `SHIP-NOW OR KILL` item on owner Cut Sheet (never "keep polishing behind a flag") |
| Pillar with no recorded trigger and no reader | Propose deletion on owner Cut Sheet |
| Generated evidence tracked in git | Propose moving out of repo |

In a **full compaction pass**, also run Axes 2–4 (Apparatus & CI tax, Dark-code
TTL, Backlog & PR eviction), the **Zero-Based Spec Challenge**, and the
**In-Use Friction Check** from
[`references/full-compaction.md`](references/full-compaction.md).

### 4. Owner gates (Cut Sheet)

Prepare owner-gated cuts as one batched
[`../user-questionnaire/SKILL.md`](../user-questionnaire/SKILL.md) **Cut Sheet**
packet (adversarially reviewed and published as a web form), or present
directly when the owner is live in chat. Everything purely mechanical in step 3
lands immediately without waiting.

Owner-gated items:
- Deleting or amending doctrine →
  [`../project-shape/references/doctrine-amendment.md`](../project-shape/references/doctrine-amendment.md).
- Deleting a requirement, a cited rule + its guard/code, a whole pillar, a dark
  subsystem, or stale epics/PRs → owner `Agreed` with `apply_now: true` on the
  Cut Sheet (or direct owner approval) is canonical sign-off for `compact` to
  delete the requirement, its coupled code, and its citing guard directly in
  **one commit** — no OpenSpec removal-delta changeset required
  ([`../../references/spec-format.md`](../../references/spec-format.md)). Record
  retired `REQ-` IDs in the commit message (they remain permanent and unused).
- Changing compaction cadence or size budgets.

### 5. Apply

- One reviewable change; fix every inbound link to a deleted file in the same
  change. Follow repo commit/review/landing rules; never rewrite git history.
- Create no new live governance document or compaction log. Prefix the commit
  subject with `compact:` (noting retired `REQ-` IDs when any) and, when `bd`
  is available, update `bd remember --key last-compaction "<YYYY-MM-DD> <sha>"`
  so cadence gates read it without a tracked log file.

### 6. Verify

- Re-run `shape-scan.sh --telemetry <repo-root>`: every size count is equal or
  smaller and no gated key regressed.
- Run project tests and `uv run ../../scripts/spec-trace-check.py <repo-root>`:
  confirm no live check broke and no stale test citations remain.
- If any number went up, explain which and why before reporting.

### 7. Report

Reply in this order:

1. Before/after Machine Check size keys (`GOVERNANCE_TOTAL_LINES`,
   `PRODUCT_FILE_COUNT`, `TEST_TOOLING_FILE_COUNT`, `STALE_CHANGE_COUNT`,
   telemetry) and `EXECUTABLE_SHAPE`.
2. Direct cuts made, by table row, with counts.
3. Source fixes made in step 2.
4. Items kept despite failing the first check, and the real failure each prevents.
5. Open owner Cut Sheet summary (and `QUESTIONNAIRE_URL=` if published). Do not
   guess answers.

## Anti-patterns

- **Archive as a second live tree** — routing agents to `archive/` or citing it
  as normative. It is history; nothing gates on it.
- **Summarizing history in place** — a shorter history in a live doc is still
  history.
- **Compaction that adds** — adding a new policy, tracker, or log file about
  staying small.
- **Silent deletion of the cited** — cutting a cited requirement or rule
  without owner approval or leaving broken tests/checks behind. Propose cutting
  the rule, its code, and its citing guard together on the Cut Sheet.
- **Guard-laundering** — adding a citation test or AST-census guard to shield a
  bloated spec instead of proposing its deletion.
- **Deleting around the owner** — treating doctrine, live-spec, or dark-code
  removal as silent housekeeping.
