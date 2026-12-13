---
name: cruft-cleanup
description: >
  Use to finish or review a refactor, rename or migration that may leave
  retired wrappers, aliases, flags, fallback branches or old callers.
metadata:
  owner: tze
  authors:
    - tze
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-13"
---

# Cruft Cleanup

Use for “finish this rename”, “can this shim go?” or “clean up this
refactor”. For architecture-wide excess use
[greenfield-parity](../greenfield-parity/SKILL.md).

1. Check the [compatibility boundary](references/compat-boundary.md).
   Determine what can move atomically and which consumers or data must
   survive the transition. In a review, report obligations and leftover
   uses with file and line evidence. Leave the tree unchanged.
2. Follow the [audit flow](references/audit-flow.md) for caller discovery,
   cleanup and verification. Use [patterns to delete](references/patterns-to-delete.md)
   to recognize obsolete code once its purpose is gone.
3. When authorized, finish the entire local migration. Update callers
   instead of preserving aliases for convenience. Verify the new path
   and any required transition, then search for remaining uses.
