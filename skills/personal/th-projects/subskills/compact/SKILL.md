---
name: compact
description: >
  Use when governance, specs, static guards, dark changes, or backlog entropy
  slow a project down, when shape-scan.sh reports OVERGROWN or UNPROVEN, at
  milestone close, or when beads-sprint / relentless-vision-pursuit pauses with
  COMPACTION DUE. Triggers: "compact this project", "compact --full", "run the
  curation round", "the scan says OVERGROWN", "too many stale epics or PRs",
  "apparatus tax is too high", "what docs or specs can we delete",
  "COMPACTION DUE".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5.2
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-12"
compatibility: >
  Needs repo-root access, git, bash, and uv (for shape-scan.sh / spec-trace-check.py).
  Optional --telemetry uses bd/gh (degrades to unknown); In-Use Friction Check
  wants a runnable product or live DB (else **[Unknown]**).
---

# Compact

Subtraction half of [`../project-shape/SKILL.md`](../project-shape/SKILL.md);
reuses its scanner, maturity tiers, and budgets without restating them. Resolve
`<th-projects>` from this `SKILL.md` and pass `REPO_ROOT="$(git rev-parse
--show-toplevel)"` to `shape-scan.sh` so git telemetry activates.

**Sample triggers:** "The scan says OVERGROWN — compact this project" · "UNPROVEN
at 60% citation — prune dead requirements instead of adding guards" · "Sprint
paused with COMPACTION DUE — run `compact --full`" · "Guards and stale epics
are slowing us down — cut the drag."

**Not for:** crashed claims/worktrees/PR-review bookkeeping (`../beads-cleanup/`);
spec↔code drift (`../spec-concretization/`); additive ideal-gap audits
(`../relentless-vision-pursuit/`); single-refactor leaf residue (`/th-engineering`
`cruft-cleanup`); machine-wide agent memory/skills (`/th-tooling`); adding a
pillar (`../project-shape/`).

## Modes, triggers, and stop rules

Run one pass. For sprint, pursuit or autopilot use the
[calling workflow's checkpoint](references/cadence.md) to determine when
and how deeply to compact. Apply the following defaults for direct requests.

- **Governance pass (default):** on `OVERGROWN` or `UNPROVEN`, or when trimming
  docs/specs. Covers pillar docs, specs, instruction files, ledgers, review
  records, and stale `openspec/changes/`. **Stop** once size flags and uncited
  requirements are cut directly or queued on the Cut Sheet.
- **Full pass (`compact --full` / periodic):** at milestone close, on
  `COMPACTION DUE`, when `DRAG_FLAGS != none` (`apparatus-tax`, `epic-sprawl`,
  `stale-prs`), or when dark feature-flagged subsystems appear. Load [`references/full-compaction.md`](references/full-compaction.md)
  for Axes 2–4, Zero-Based Spec Challenge, and In-Use Friction Check. **Stop**
  once all axes are evaluated, direct cuts landed, and remaining cuts sit on
  the Cut Sheet (even if `SHAPE_SIZE_FLAGS=none`).

## The test (dead weight + rent check)

1. **Dead weight:** Nothing checks, tests, or decides from it → delete directly.
   History belongs in git or `about/archive/` (skipped by scans and agents).
2. **Rent check:** Even if a test, check, or guard cites it — what real failure
   does it prevent, what tax did it charge in 60 days, and would a zero-based
   build for `MATURITY_TIER` include it? (If `MATURITY_TIER=undeclared`, infer
   from doctrine `vision.md` as `**[Inferred]**` and propose declaring it.)

Distinguish **behavior tests** (pinning live seams) from **self-referential
governance, prose, or AST-census guards**. A citing guard never immunizes a
low-rent rule — propose deleting rule + coupled code + citing guard together on
the Cut Sheet.

## Procedure

### 1. Measure & Find the Source

```bash
bash <th-projects>/subskills/project-shape/scripts/shape-scan.sh --telemetry "$REPO_ROOT"
```

Keep `## Executability and Size` and all `## Machine Check` keys as the
**before** baseline (note untracked governance files; depth-2 dir counts and
top-10 docs print directly; consult
[`../project-shape/references/maturity-rubric.md`](../project-shape/references/maturity-rubric.md)
only when unclear). For each flag or hotspot, identify the rule, template,
guard, or workflow causing growth — fix directly if non-gated, or queue on the
Cut Sheet if doctrine, spec, or cited guard.

### 2. Classify

Mark each candidate **keep** (name the failure/decision), **merge**, **delete
directly**, or **Cut Sheet**. Any deletion or semantic edit in doctrine
(`about/heart-and-soul/` or `.syzygy/governance/doctrine/`) always routes to
Step 3.

| Candidate | Default |
|-----------|---------|
| Resolved review-round files / evidence | Delete directly (archive only if owner wants readable) |
| Decision records in the live tree | Move to `about/archive/` or delete (git keeps them) |
| Resolved open-item ledger entries | Remove entry directly (parked/rejected ideas stand) |
| Superseded non-doctrine rule or RFC (replacement adopted, no live spec `Source:` refs) | Delete directly; no tombstone |
| Dated "Update:" / "decided X, now Y" prose | Rewrite in place to present tense |
| Instruction-file text unneeded before acting | Move behind pointer, or delete |
| Duplicate rule in two places | Keep one; point the other at it |
| Uncited req (>30d old, not actively in flight) | Cut Sheet (delete); add real behavior test only if live behavior depends on it |
| Cited req, rule, or self-referential guard failing rent check | Cut Sheet (delete rule + coupled code + citing guard together) |
| Active `openspec/changes/` dir >30d without cutover | Cut Sheet (`Archive/sync` if already shipped, `Ship now`, `Kill now`, or `Dated exception`; never "keep polishing") |
| Pillar with no trigger and no reader | Cut Sheet (delete pillar) |
| Generated evidence tracked in git | Cut Sheet (move out of repo) |

Full pass: also run Axes 2–4, Spec Challenge, and Friction Check via
[`references/full-compaction.md`](references/full-compaction.md).

### 3. Owner Gates (Cut Sheet)

Direct deletions in Step 2 land immediately. Batch owner-gated cuts into one
[`../user-questionnaire/SKILL.md`](../user-questionnaire/SKILL.md) **Cut Sheet**
(`~/.tmp/user-questionnaire/<repo>-<date>-compact/packet.md`), or present live
in chat. Load [`references/cut-sheet-protocol.md`](references/cut-sheet-protocol.md)
when drafting a Cut Sheet or applying owner answers in Phase B.

- **Authority:** doctrine routes via
  [`../project-shape/references/doctrine-amendment.md`](../project-shape/references/doctrine-amendment.md).
  For requirements, cited rules/guards, pillars, dark code, and stale epics,
  cite [`../../references/spec-format.md`](../../references/spec-format.md) in
  `Authorization boundary`: owner `Agreed` + `apply_now: true` (or direct chat
  approval) authorizes `compact` to delete req + code + guard in **one commit**
  without an OpenSpec removal changeset. External actions (`gh pr close`) still
  require explicit owner confirmation at apply time. Compaction deletes code,
  specs, guards, dark tables/flags, and stale beads — never owner/user raw data
  or live personal schemas without a verified backup and explicit owner gate.

### 4. Apply

- **Preflight:** inspect `git status --porcelain` (leave unrelated dirty files
  untouched; stage explicit paths via `git add -- <paths>`, never `git add -A`
  or `git checkout -- .`), inspect non-main worktrees (`git worktree list
  --porcelain`), and when `.beads/` exists run `uv run
  <th-projects>/subskills/beads-cleanup/scripts/cleanup_scan.py --repo-root
  "$REPO_ROOT"` to exclude paths modified on live sprint branches.
- **Pre-delete sweep:** before deleting any file, active change, or `REQ-` ID:
  (1) grep the whole repo including dotdirs (`rg --hidden --glob '!.git' -F
  "<relpath-or-basename>"` and `rg --hidden --glob '!.git' -i
  "REQ[-_]<spec>[-_]<nnn>"`) across code, tests, CI, scripts, configs, and
  `.{claude,codex,gemini,opencode}/skills/` — fix/remove consumers together;
  (2) check `openspec/changes/*/specs/` for active `MODIFIED`/`REMOVED` deltas
  targeting a retired main req and resolve them together; (3) when retiring the
  last req in `openspec/specs/<cap>/spec.md`, delete `openspec/specs/<cap>/` —
  if an active delta targets `<cap>`, also retire it or add initial `## Purpose`
  (≥ 50 chars); (4) batch-query live beads (`bd -C "$REPO_ROOT" list --status
  open,in_progress,blocked --brief --json --limit 0 | jq -c '(if type=="object"
  and (.data|type=="array") then .data else . end) | [.[]|{id,status,spec_id,parent,title}]'`)
  and match target slugs/IDs as substrings so no bead stays runnable for a
  killed change or spec.
- **Record cadence (no log file):** prefix commits `compact:` (governance) or
  `compact(full):` (full), listing retired `REQ-` IDs (permanent, never
  reused). When `[ -d "$REPO_ROOT/.beads" ]` and `bd` exists, read prior `bd -C
  "$REPO_ROOT" recall last-compaction` first, preserve prior `last_full=` on
  governance passes (only `mode=full` updates `last_full=`), never overwrite an
  unresolved `status=cut-sheet-pending; packet=<other>` with `packet=none`, and
  store `bd -C "$REPO_ROOT" remember "<YYYY-MM-DD> <sha> (mode=<governance|full>;
  last_full=<YYYY-MM-DD> <sha|none>; status=<clean|cut-sheet-pending|applied>;
  packet=<path|none>)" --key last-compaction` (using current `HEAD` on clean or
  Cut-Sheet-only runs).

### 5. Verify & Report

- Re-run `shape-scan.sh --telemetry "$REPO_ROOT"`: size counts equal/smaller
  and `SHAPE_SIZE_FLAGS`, `DRAG_FLAGS`, `EXECUTABLE_SHAPE`, and
  `MATURE_TRACEABILITY_GATE` unregressed (owner-approved pillar deletion
  expectedly lowers `SHAPE_LEVEL` and flips `MATURE_TRACEABILITY_GATE=FAIL`).
  Explain any metric that rose.
- Run scoped tests per repo `ci-discipline` (skip redundant hosted CI lanes for
  doc-only trims) into `"${TMPDIR:-/tmp}/compact-tests.log"`. When `[ -d
  "$REPO_ROOT/openspec" ]`, run `uv run <th-projects>/scripts/spec-trace-check.py
  "$REPO_ROOT" > "${TMPDIR:-/tmp}/compact-trace.log" 2>&1` (confirm zero **new**
  errors vs baseline) and verify zero active `spec.md` files lack `^### Requirement:`.
- **Report** for a cold reader in plain sentences: (1) one-sentence outcome;
  (2) before/after table for `EXECUTABLE_SHAPE`, `SHAPE_SIZE_FLAGS`,
  `DRAG_FLAGS`, and every moved/flagged/telemetry metric; (3) direct cuts by
  plain category with counts; (4) source fixes; (5) kept candidates and the
  failures they prevent; (6) open Cut Sheet summary and `QUESTIONNAIRE_URL=`.

## Anti-patterns

- **Archive as live tree** — routing agents to `archive/` or citing it as law.
- **History in place** — shorter history in a live doc is still history.
- **Compaction that adds** — new policy docs, trackers, or compaction logs.
- **Splitting instead of cutting** — splitting a >500-line RFC or spec into smaller files to clear `oversized-doc` without lowering `GOVERNANCE_TOTAL_LINES`.
- **Silent deletion of the cited** — cutting cited rules without owner sign-off or leaving broken checks.
- **Guard-laundering** — adding citation/AST guards to protect bloated specs.
- **Deleting around the owner** — treating doctrine, live-spec, dark-code, or epic removal as housekeeping.
