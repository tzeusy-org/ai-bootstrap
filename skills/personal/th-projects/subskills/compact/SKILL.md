---
name: compact
description: >
  Use for a recurring compaction pass over one project's governance: measure
  the shape, find what makes documents accumulate, delete what no check, test
  or decision depends on, and report before/after counts. Covers pillar docs,
  specs, instruction files (AGENTS.md, CLAUDE.md), decision logs, ledgers and
  review records. Triggers: "compact this project", "run the curation round",
  "prune the governance", "the scan says OVERGROWN", "AGENTS.md is too long",
  "what docs can we delete", "agents spend too long reading before acting",
  "repeat the compaction".
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-08"
compatibility: >
  Needs repo-root access, git, and sibling project-shape's shape-scan.sh
  (bash; uv for navigator validation). Without the scanner, count files and
  lines by hand and say the scores are unmeasured.
---

# Compact

A project's governance grows by default: every audit, review and decision
leaves a document and nothing removes one. This pass removes them. It is the
subtraction half of [`../project-shape/SKILL.md`](../project-shape/SKILL.md)
and uses its model, scanner and budgets without restating them.

**Not for:** stale beads, claims or worktrees (`../beads-cleanup/`); dead code
after a refactor (`/th-engineering` cruft-cleanup); agent memory, skill
catalogs or transcripts (`/th-tooling`); deciding whether a missing pillar
should be added (`../project-shape/`).

## When to run

- At each milestone close, unless the owner set another cadence.
- Whenever the scan reports `EXECUTABLE_SHAPE=OVERGROWN`.
- When agents visibly read governance for longer than they work.

One pass per run. Stop when no size flag remains, or when everything left
needs an owner decision. Do not loop to polish.

## The test

For every governance document, section and rule:

> Does it let a check, a test or a decision happen that otherwise could not?

If not, it leaves the live tree. "It records what happened" is not a yes:
live governance is present tense, and history lives in git and/or a dedicated
archive folder (`about/archive/` by default; the scan skips any `archive/`
directory and agents do not read one unless asked).

## Procedure

### 1. Measure

```bash
bash ../project-shape/scripts/shape-scan.sh <repo-root>
```

Keep the `## Executability and Size` block and the Machine Check keys as the
**before** numbers. Add two lists the scan does not print: the ten longest
governance documents, and file counts per governance directory. Interpret
with `../project-shape/references/maturity-rubric.md` only if a number is
unclear.

### 2. Find the source

Deleting output without fixing what produces it buys one quiet month. For
each size flag and each fast-growing directory, name the rule, template or
workflow that makes documents accumulate there (an "always record", a
per-review file, a ledger nothing prunes, a scaffold that creates five of
everything). The source fix is part of this run's change.

### 3. Classify

Apply the test to each candidate. Every item ends as **keep** (name the
check, test or decision it enables), **merge**, or **delete**.

| Candidate | Default |
|-----------|---------|
| Review-round files and evidence whose findings are resolved | Delete; archive only if the owner wants them readable |
| Decision records, anywhere in the live tree | Move to the archive folder, or delete (git keeps them) |
| Open-item ledger entries that are resolved | Remove the entry; a parked or rejected idea still stands |
| A rule or RFC superseded by a later one | Remove the old one from the live tree; no tombstone |
| Dated "Update:" or "decided X, now Y" text inside a live doc | Rewrite to present tense |
| Instruction-file text an agent does not need before acting | Move behind a pointer, or delete |
| The same rule stated in two places | Keep one; point the other at it |
| A requirement no test cites | Add the test, or remove the requirement |
| A spec far ahead of code that is on hold | Remove until the work resumes |
| A pillar with no recorded trigger and no reader | Propose deletion to the owner |
| Generated evidence tracked in git | Propose moving it out of the repo |

### 4. Owner gates

These are the owner's decisions; prepare them, do not take them:

- Deleting or amending doctrine →
  `../project-shape/references/doctrine-amendment.md`.
- Removing or changing a requirement → a changeset with sign-off
  (`../../references/spec-format.md`).
- Deleting a whole pillar, or anything a check or script reads.
- Changing the cadence or the budgets.

Batch several gates into one packet with `../user-questionnaire/` rather
than asking one at a time. Everything else in the table is deleted without
asking, in one reviewable change.

### 5. Apply

- One change. Fix every inbound link to a deleted file in the same change.
- Follow the repository's own commit, review and landing rules. Never rewrite
  git history to make the repo smaller.
- Create no new live governance document. The run's record is the commit
  message and the report, not a compaction log.

### 6. Verify

- Re-run the scan: every count is equal or smaller, and no key that existing
  automation gates on got worse.
- Run the project's tests and
  `uv run ../../scripts/spec-trace-check.py <repo-root>`: nothing a check
  read was deleted.
- If a number went up, say which and why before reporting.

### 7. Report

Reply with, in this order:

1. Before/after for each Machine Check size key, and total governance lines.
2. What was deleted, by row of the table, with counts.
3. Source fixes made in step 2.
4. What was kept despite failing the test at first look, and what it enables.
5. Owner gates still open, as a short list. Do not guess the answers.

## Anti-patterns

- **Archive as a second live tree** — routing agents to the archive, or citing
  it from live docs as if it governed. It is history; nothing gates on it.
- **Summarizing history in place** — a shorter history in a live file is
  still history.
- **Compaction that adds** — a new policy, tracker or log about staying small.
- **Trimming the cited** — cutting a requirement or rule that a test or check
  depends on because its document was long. Shorten the prose, keep the rule.
- **Deleting around the owner** — treating a doctrine or spec removal as
  housekeeping.
