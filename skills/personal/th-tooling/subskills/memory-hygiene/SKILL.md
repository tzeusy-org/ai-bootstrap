---
name: memory-hygiene
description: >
  Use for “compact my notes to self”, “AGENTS.md is huge” or “clean up bd memories” when durable agent knowledge is duplicated or stale.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Uses the selected memory store and its native tools.
---

# Memory Hygiene

Inventory the requested AGENTS.md notes or Beads memories once. Check
CLAUDE.md only for factual drift. Leave user instructions, active coordination
(including heartbeats and .pm folders) and the store’s header and format intact.

Batch checks of referenced files, commands and flags against current sources.
Merge duplicates and superseded status into a dated statement of current
behavior. Retire confirmed orphans. Split mixed entries so safety rules,
regression warnings and useful lessons survive even when status expires.
Keep disputed or unverifiable entries and explain the uncertainty.

Propose a per-store diff with before and after counts. Apply on approval and
recheck counts and guardrails. Use Git diffs and authorized commits only for
tracked stores. For Beads, check local command help before any replacement
or deletion, then verify with `bd memories`. Preserve unrelated entries.
