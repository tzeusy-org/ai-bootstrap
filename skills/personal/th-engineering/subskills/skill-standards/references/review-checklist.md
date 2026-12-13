# Skill review checklist

Use the [quality bar](quality-bar.md) for the criteria. A review reports
evidence. The implementation owner makes corrections.

## Establish the baseline

Read the canonical skill, applicable project rules, adapters and resources
affected by the change. Identify the decisions that should change and
those that must survive. For a superskill check [routing and discovery](superskills.md).

Inspect the auditor and dependencies. From the trusted skill-standards
directory, run against the target or a disposable copy without links.

```bash
uv run scripts/audit_skill.py "$target" --strict
```

For this repository the catalog gate is
`uv run scripts/audit_skill.py --all "$repo/skills/personal" --strict`.
Resolve errors and investigate warnings. Never refresh dates or lower
thresholds just to clear a failure.

## Exercise the decisions

- Try a realistic request, a plausible near miss and, for a router, both
  broad and focused requests. Check the selected route, action taken,
  withheld actions and evidence produced. A clean case catches invented
  findings.
- For consequential changes, separate prompts and scoring criteria under
  `evals/`. Give fresh readers only the prompts and skill. Compare decisions
  before and after, accepting equivalent solutions. Include an unfamiliar
  example to distinguish transfer from repeating a worked example.
- When trimming, check whether the shorter version preserves a
  non-obvious owner preference and its exception. Restore a lost decision
  rule at the point of use.
- Inspect helpers and imports before executing them. Test success and
  relevant failure paths with isolated inputs and no credentials. Compare
  the produced artifacts with the promised result.

## Verify the final package

Check the affected catalog entries and canonical links. Confirm internal
subskills stay private to their router. Rerun the package audit on the
final version. State the revision or working diff, evidence, unresolved
risks and checks that could not run. Keep structural results separate
from judgments about usefulness.
