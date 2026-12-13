---
name: ci-discipline
description: >
  Use to place or reuse a gate, review required checks and merge queues,
  or diagnose slow, duplicate or clogged pipelines.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Opus 5.5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-13"
---

# CI Discipline

Use for “why did this run twice?”, “why is CI slow?” or “can we reuse this
green run?”. For a specific failing test see [diagnosis](../diagnosis/SKILL.md).
For test value see [test-rigor](../test-rigor/SKILL.md).

## What does the verdict cover?

Compute each verdict once where the project assigns it. Check three things
before reusing it.

- **Content.** Compare the actual checkout, base and merge result with what
  will land. `git rev-parse HEAD^{tree}` excludes local edits.
- **Coverage.** Verify required jobs, variants and assertions actually ran.
  A skipped job, empty selection, masked failure or unavailable result
  leaves the required behavior unverified.
- **Inputs.** Check workflow, dependencies, runtime and policy. A different
  SHA can have equivalent inputs. Identical source can run in a different
  environment. Respect revision-specific check requirements.

## Decide where the broad gate runs

| Landing path | Broad verification |
|---|---|
| Required queue or hosted check covering the landing tree | Run there. Reuse the result without a local duplicate. |
| Stale base | Obtain evidence for the updated candidate. If policy accepts PR-only coverage and post-merge detection, disclose the limitation. |
| Direct landing or no required hosted coverage | Run the full local gate on the final candidate. A local pass cannot satisfy a required hosted check. |

Iterate on affected tests. Reproduce specific failures and recheck changed
inputs. When each push starts CI, batch work into reviewable increments.
Rebase only for a conflict or project requirement. Reviewers inspect the
hosted result and target uncovered risks.

## Pipeline audits

Map events to jobs and required outcomes. Read what each command executes.
Measure a dated sample including failures and superseded runs. Separate
queue wait, setup and execution along the critical path. Compare median
and tail time to green and runs per merged PR. See
[GitHub Actions](references/github-actions.md) for selection and measurement.

Report the measured cause and remedy. When authorized to change the
pipeline, start at the first applicable rung and remeasure on a comparable
sample. Label estimates until verified.

1. Remove duplicate triggers, superseded PR work and repeated broad runs.
2. Keep local guards cheap and PR checks focused. Widen uncertain selection
   for shared inputs, renames and deletions. Verify the required verdict
   fails on missing work. Document placement with the change.
3. Reduce setup with correctly keyed caches while preserving test isolation.
4. Balance shards by duration.
5. Compare peak job demand with runner capacity and cost.
6. Condense redundant tests only when execution is the bottleneck.

Fix flakes at the source. If policy allows quarantine, retain an owner,
expiry, scheduled measurement and return criterion. Report retries.
