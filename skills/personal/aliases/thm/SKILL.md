---
name: thm
description: Short alias for the th-microservices skill. Only the user invokes it, by typing /thm.
disable-model-invocation: true
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# /thm → th-microservices

Alias only; it has no instructions of its own.

Load the `th-microservices` skill now and follow it in full, passing along these
arguments unchanged: $ARGUMENTS

- Claude Code: call the Skill tool with `skill: "th-microservices"` and the arguments above.
- Without a Skill tool, load `th-microservices` by catalog name. In a flattened
  catalog its entry is `../th-microservices/SKILL.md` relative to this alias directory.
  From the canonical `aliases/thm/` directory use `../../th-microservices/SKILL.md`.
