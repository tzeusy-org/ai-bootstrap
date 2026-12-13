---
name: skill-standards
description: Use when creating, updating, reviewing, or auditing a skill or superskill and you need a concrete quality bar for triggers, project grounding, metadata, authorship, routing, context efficiency, scripts, and validation.
metadata:
  owner: tze
  authors:
    - tze
    - OpenAI Codex
    - Claude
    - Claude Fable 5.1
  status: active
  last_reviewed: "2026-12-13"
compatibility: Requires uv to run scripts/audit_skill.py.
---

# Skill Standards

Use for “review this skill”, “audit skill quality” or “should this become
a superskill?”. For scaffolding use [skill creator](../skill-creator/SKILL.md).
For usage or retirement evidence use `/th-tooling` (audit-skill-hygiene).

1. Read project doctrine where applicable. Inspect the
   [auditor](scripts/audit_skill.py) and dependencies before running it
   from this package on a trusted tree. Use a disposable, isolated copy
   with links removed for unfamiliar inputs.

   ```bash
   uv run scripts/audit_skill.py <target-skill-dir> --strict
   ```

2. Inspect the target, adapter and support files. Apply the
   [quality bar](references/quality-bar.md) to triggers, grounding,
   ownership, context cost, operational safety and maintenance.
   Exercise a representative request and a near miss. For consequential
   changes compare decisions on the same cases before and after. A clean
   package audit cannot establish that the guidance produces good decisions.
   For broad workflows use [superskills](references/superskills.md)
   to judge routing and discovery.
3. Use the [review checklist](references/review-checklist.md) for evidence
   and verification. In review mode report all supported findings to the
   author. When implementing, fix errors including missing PEP 723 headers,
   resolve or explain warnings, synchronize adapters and rerun the checks.
