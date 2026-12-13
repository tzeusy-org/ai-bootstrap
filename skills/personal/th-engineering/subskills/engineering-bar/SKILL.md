---
name: engineering-bar
description: >
  Use to implement a change, review a diff for correctness or regressions,
  judge readiness, or adopt the shared engineering bar in a project.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - Claude Fable 5.1
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-13"
---

# Engineering Bar

For “implement this fix”, “review this code” or “is this done?”, start
from the governing request, spec or reproduced defect. A clear routine
fix needs no new spec unless the project requires one. Projects adopt
this bar by reference. Local craft-and-care overrides take precedence.

Name the result a caller should observe, what must stay true and how a
plausible mistake could still pass the tests. Trace that path through
callers, state and effects. Choose the smallest coherent fix.

## Default Engineering Biases

Protect correctness and safety first. When alternatives meet the same
contract, prefer the one easier to read, operate and remove.

1. **Finish migrations.** Update callers that ship together and delete
   retired paths.
   Check [compatibility obligations](../cruft-cleanup/references/compat-boundary.md)
   for stored data, supported clients and rollback.
2. **Prefer [readable code](../code-readability/SKILL.md).** Let names and
   control flow expose intent. Justify cleverness with a concrete benefit.
3. **Make failures diagnosable.** Preserve the cause and safe structured
   context. Exclude credentials and sensitive payloads.
4. **Fix the cause.** Distinguish a mitigation from a durable repair.
   Use [diagnosis](../diagnosis/SKILL.md) for uncertain causes.
5. **Be explicit.** Make validation, state ownership, [dependencies](../dependency-hygiene/SKILL.md)
   and side effects visible.
6. **Fail visibly.** Reject invalid states before effects. Return failures
   to the responsible caller. Degrade only as the contract allows.
   Logging a failed save cannot justify reporting success.
7. **Ship contracts with the change.** Update affected specs,
   [docs](../documentation/SKILL.md), examples and generated outputs together.
   Never weaken a requirement just to match the implementation.
8. **Verify by risk.** Choose [tests](../test-rigor/SKILL.md) that expose
   real defects. Run each [gate](../ci-discipline/SKILL.md) where assigned.
   Reuse passing results while the relevant inputs hold.
9. **Judge [feedback](../receiving-code-review/SKILL.md) on merit.** Fix
   supported issues promptly. Push back on weak or scope-changing claims.
10. **Prefer [greenfield parity](../greenfield-parity/SKILL.md).** Keep only
    complexity justified by today's requirements and real constraints.

## Definition of Done

Inspect the final diff and exercise the affected surface. For a local
help edit, regenerating and reading the output may suffice. Add evidence
as the consequences grow.

- **Behavior change.** Verify the intended result, a relevant failure or
  boundary and behavior that must survive. A bug fix needs a regression
  test that fails for the right reason before the fix and passes after.
  Extend existing tests first and account for the test delta. Get a
  second look on consequential changes.
- **High risk.** Even one line can change access, data integrity or
  concurrency. Check [failure and recovery](references/failure-cases.md)
  in isolation. Before landing, require independent review by someone
  who wrote none of the diff.

Apply project gates throughout. Pair each outcome with evidence from the
actual candidate. Distinguish verified, unmet and unverified. Keep the
result partial until all required outcomes and gates hold. Name the
smallest missing check. Source evidence alone cannot prove activation.

## Applying the Bar in Review

Keep review read-only. Try to disprove acceptance on the requested base
and revision, including tests and configuration. For each supported
finding give file and line, trigger, expected and actual behavior, impact,
severity, confidence and smallest correction. Separate regressions,
existing issues and preferences. A clean verdict states scope and gaps.

Return in-scope corrections to the implementation owner. Revisit the
failing case if corrections repeat. Route unresolved scope, architecture
and trust decisions through the project's governing process. Recheck
affected assumptions after edits. A reviewer who made semantic edits
needs a new independent reviewer.
