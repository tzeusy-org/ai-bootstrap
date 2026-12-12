---
name: refresh-snapshots
description: >
  Use for “relink skills”, “is my harness healthy?”, “refresh snapshots” or an explicit request to update dependencies.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Requires Bash, Python 3 and Git in a dotfiles checkout with ai-bootstrap.
---

# Refresh Snapshots

For a health check run `bash "$PKG/scripts/harness_doctor.sh"` with PKG set
to this workflow directory. The [doctor](scripts/harness_doctor.sh) checks
catalog entries, recorded submodule status and required binaries under
`DOTFILES_DIR` (default ~/.dotfiles). A failure includes unavailable probes.
It does not start a shell, check Beads, compare all sources or establish
runtime health.

For a refresh, select the relevant section of the
[flow catalog](references/snapshot-flows.md). Default to focused skill
relinking. Confirm the actual checkout, installed targets and local state
first. Preserve manual changes, unexpected links and in-progress work.
Stop on conflicts, uncertain ownership or failed probes.

Perform dependency restores or upgrades only when requested and scoped.
Full bootstrap may advance dependencies. Never substitute it for relinking.
Report each affected flow, before and after state, verification and any
pending change. Diagnose failed checks before continuing. Commit only with
authority. Update the catalog and applicable doctor probes together when
flows change.
