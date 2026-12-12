---
name: audit-skill-hygiene
description: >
  Use for read-only catalog measurement from Claude Code and Codex events. Triggers include “audit skill usage”, “which skills are unused?” and “is our skill catalog bloated?”.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Requires uv (Python 3.9+), Git, ai-bootstrap and access to both transcript roots for full coverage.
---

# Audit Skill Hygiene

Choose a fixed UTC instant. With permission to process both sources, run
[the usage audit](scripts/skill_usage_audit.py) from the repository root.

```bash
uv run skills/personal/th-tooling/subskills/audit-skill-hygiene/scripts/skill_usage_audit.py \
  --repo-root . --as-of "$AS_OF_UTC"
```

Default roots are ~/.claude/projects and ~/.codex/sessions. Use
`--claude-dir` and `--codex-dir` for approved alternatives. The linker’s
`--repo-catalog-manifest` excludes external and private roots. The matrix
covers each selected repository skill and alias once, including checked-out
submodule skills. A supplied `--catalog-manifest` must also be repository-only.
Historical profiles annotate matching rows only. The JSON report includes
an approximate frontmatter cost (characters divided by four) and source age.
Project selected fields with `--json | jq '.coverage'` when investigating gaps.

## Evidence and limits

The scanner streams plain JSONL into aggregate counters. Keep raw data,
identifiers and paths private. Both windows (90 and 30 days by default)
include their endpoints and use timestamped events regardless of file age.
Report the UTC instant and both window lengths if changed.

- Claude counts assistant Skill calls and complete user slash-command
  envelopes. Codex counts response-item read_file calls with a structured
  SKILL.md path. Prose, tool output and argument mentions do not qualify.
- Native injection, shell reads and other clients may be invisible. Alias
  and router events are separate observations. Never infer unique sessions.
- Coverage requires a recognized event from each client on every UTC
  date touched by the window and no input errors. Claude messages and
  Codex response-item messages or named function calls can establish
  activity without a skill call. Generic or wrong-client events cannot. Missing dates can reflect
  inactivity. Even dense dates cannot prove complete retention. Check the
  [retention policy](../transcript-retention/SKILL.md) and report known
  omissions, including compressed files or missing submodules.
- With gaps, treat counts as lower bounds and zeros as insufficient evidence.
  Protect new or unknown-age skills. For established skills with adequate
  evidence, three or more observations favor retention, one or two warrant
  review and zero warrants follow-up only. Native discovery guards remain
  measurement-limited.

This audit makes no catalog changes. Any later exclusion, move or relink
needs separate approval, rollback and verification of the source and mirrors.
