---
name: greenfield-parity
description: >
  Use for architectural complexity audits, rewrite decisions and
  repeatable reconciliation of findings against an existing backlog.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5.1
  status: active
  last_reviewed: "2026-12-13"
compatibility: The delta workflow needs no special tools. Beads reconciliation uses bash, bd, jq, realpath, sha1sum and sha256sum. Owner questionnaires use th-projects, uv, Python 3.11+ and independent review.
---

# Greenfield Parity

Use for “would we build this from scratch?”, “is this over-engineered?”
or “rerun the audit without duplicate issues”. For one completed
migration use [cruft-cleanup](../cruft-cleanup/SKILL.md). For project-wide
health use `/th-projects`.

## Compare designs

Follow the [delta workflow](references/delta-workflow.md). Sketch the
simplest design for today's requirements **before** reading implementation.
If already familiar with the code, use an independent reader for the
sketch or disclose the limitation.

Start at interfaces. Compare caller burden, operational guarantees and
[compatibility obligations](../cruft-cleanup/references/compat-boundary.md).
Account for real constraints the sketch missed. Leave unsupported judgments
open. Recommend replacement only when it beats incremental change on the
same criteria.

A review ends with the delta report. Only an authorized implementer
removes confirmed residue. Send changes to scope, support promises,
trust or concurrency through the project's governing process.

## When authorized to reconcile

Use the [idempotent audit](references/idempotent-audit.md) and run
[ledger.sh](scripts/ledger.sh) `[repo_root] [closed_limit] [packet_repo]`
before filing. In a worktree pass the project name used for questionnaires.
Check current ownership, prior decisions and full acceptance. A rerun on
unchanged evidence leaves the backlog unchanged. Stop filing on an
incomplete snapshot.

Get separate authorization before publishing a
[questionnaire](../../../th-projects/subskills/user-questionnaire/SKILL.md).
Use the [owner dossier rules](references/idempotent-audit.md#owner-dossier-closeout)
only for requested decision work.
