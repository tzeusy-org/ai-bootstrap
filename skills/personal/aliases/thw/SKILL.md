---
name: thw
description: Short alias for the th-writing skill. Only the user invokes it, by typing /thw.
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

# /thw → th-writing

Alias only; it has no instructions of its own.

Load the `th-writing` skill now and follow it in full, passing along these
arguments unchanged: $ARGUMENTS

- Claude Code: call the Skill tool with `skill: "th-writing"` and the arguments above.
- Without a Skill tool, load `th-writing` by catalog name. In a flattened
  catalog its entry is `../th-writing/SKILL.md` relative to this alias directory.
  From the canonical `aliases/thw/` directory use `../../th-writing/SKILL.md`.
