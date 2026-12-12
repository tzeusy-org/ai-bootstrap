---
name: thp
description: Short alias for the th-projects skill. Only the user invokes it, by typing /thp.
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

# /thp → th-projects

Alias only; it has no instructions of its own.

Load the `th-projects` skill now and follow it in full, passing along these
arguments unchanged: $ARGUMENTS

- Claude Code: call the Skill tool with `skill: "th-projects"` and the arguments above.
- Without a Skill tool, load `th-projects` by catalog name. In a flattened
  catalog its entry is `../th-projects/SKILL.md` relative to this alias directory.
  From the canonical `aliases/thp/` directory use `../../th-projects/SKILL.md`.
