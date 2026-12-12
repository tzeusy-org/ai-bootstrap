---
name: th-tooling
description: >
  Use for AI harness hygiene, including “which skills are used?”, “audit MCP servers”, “review my dotfiles”, “relink skills”, “compact agent memory” and “clean up old transcripts”. Also use for authorized manual steps that require the user’s terminal.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Assumes a dotfiles checkout with ai-bootstrap for harness work. Some checks require uv and Git.
---

# TH Tooling

Load one internal workflow per task. Resolve links from this SKILL.md. For
discovery, list names only with `rg '^name:' "$PKG"/subskills/*/SKILL.md`
where PKG is this file’s directory.

| Intent | Workflow |
|---|---|
| Measure catalog use from events, read only | [Skill usage](subskills/audit-skill-hygiene/SKILL.md) |
| Compare configured MCP servers, permissions and hooks with evidence | [Config audit](subskills/config-surface-audit/SKILL.md) |
| Find conflicting aliases, exports and startup configuration | [Dotfiles review](subskills/dotfiles-review/SKILL.md) |
| Check installed state, relink skills or perform a specific requested upgrade | [Snapshot flows](subskills/refresh-snapshots/SKILL.md) |
| Inventory session storage or plan retention | [Transcript retention](subskills/transcript-retention/SKILL.md) |
| Consolidate durable notes in AGENTS.md or Beads | [Memory hygiene](subskills/memory-hygiene/SKILL.md) |
| Hand off an approved interactive step in any project | [User-run scripts](subskills/user-run-scripts/SKILL.md) |

A full hygiene sweep covers the inspections above through memory hygiene.
Use the static doctor for snapshots. Exclude script handoff and all mutations.
Respect access boundaries, skip unavailable inputs and report gaps. Work
sequentially unless delegation is allowed and independent, then use at most
two workers at once at the lowest suitable effort. Give each a workflow
path, approved inputs and a request for findings with sanitized evidence.
Stop at the agreed scope and combine findings before proposing changes.

Keep credentials, ignored dotfiles and machine overrides out of scope.
Only authorized aggregate readers may process session events and config.
Never display raw records or values. Skill usage measurement never archives
or moves anything. Separate changes need specific authority and verification.

For skill creation use /th-engineering skill-creator, for quality review
use skill-standards. Handle implementation work under /th-engineering.
If intent is unclear, clarify before opening private inputs.
