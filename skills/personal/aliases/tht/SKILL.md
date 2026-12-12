---
name: tht
description: Short alias for the th-tooling skill. Only the user invokes it, by typing /tht.
disable-model-invocation: true
metadata:
  owner: tze
  authors:
    - tze
    - OpenAI Codex
    - Claude Opus 5.5
  status: active
  last_reviewed: "2026-12-12"
---

# /tht → th-tooling

Alias only; it has no instructions of its own.

Load the `th-tooling` skill now and follow it in full, passing along these
arguments unchanged: $ARGUMENTS

- Claude Code: call the Skill tool with `skill: "th-tooling"` and the arguments above.
- Without a Skill tool, load `th-tooling` by catalog name. In a flattened
  catalog its entry is `../th-tooling/SKILL.md` relative to this alias directory.
  From the canonical `aliases/tht/` directory use `../../th-tooling/SKILL.md`.
