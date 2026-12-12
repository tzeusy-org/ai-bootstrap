---
name: thd
description: Short alias for the th-design skill. Only the user invokes it, by typing /thd.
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

# /thd → th-design

Alias only; it has no instructions of its own.

Load the `th-design` skill now and follow it in full, passing along these
arguments unchanged: $ARGUMENTS

- Claude Code: call the Skill tool with `skill: "th-design"` and the arguments above.
- Without a Skill tool, load `th-design` by catalog name. In a flattened
  catalog its entry is `../th-design/SKILL.md` relative to this alias directory.
  From the canonical `aliases/thd/` directory use `../../th-design/SKILL.md`.
