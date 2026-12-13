---
name: test-rigor
description: >
  Use to write or review tests, check what a green run proves, identify
  missing coverage, or assess suite growth, cost and redundancy.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5
    - Claude Fable 5.1
    - Claude Opus 5.5
  status: active
  last_reviewed: "2026-12-13"
---

# Test Rigor

Use for “review these tests”, “what would this catch?” or “what can we
cut?”. For a specific failure use [diagnosis](../diagnosis/SKILL.md).

Start from the changed behavior. Which plausible defect would turn the
nearest test red? What could still be wrong while every test passes?

1. **Observe the contract.** Exercise the real entry point. Check results,
   state and required or forbidden effects. One outgoing request and one
   durable record are different promises. Observe the boundary that matters.
2. **Prove the regression.** A bug fix needs a test failing for the intended
   reason on broken code and passing on the fix. Use an isolated comparison.
   Check collection and setup before trusting either result.
3. **Choose edges by risk.** Cover the boundary, invalid state, partial
   failure, ordering or recovery case that could change the outcome.
4. **Derive expectations independently.** Use known examples, a separate
   reference or an invariant. A copy of the algorithm can share its bug.
5. **Preserve the relevant semantics.** Exercise owned logic. Substitute at
   [dependency boundaries](../dependency-hygiene/references/seams-and-dependencies.md).
   A fake conflict proves caller handling. Storage guarantees require a
   faithful store.
6. **Control nondeterminism.** Isolate state, time and ordering. Fix flakes.
   Follow [CI discipline](../ci-discipline/SKILL.md) for quarantine. Never
   retry until green or silently drop coverage.
7. **Localize failures.** Name the expected behavior. Show the failing
   input and difference without exposing sensitive data.
8. **Keep setup legible.** Reuse factories while keeping the condition
   under test visible.
9. **Keep tiers targetable.** Separate isolated checks from those needing
   infrastructure. Run the final gate where the project assigns it.
10. **Justify growth.** Extend the nearest suitable test first. Add coverage
    for a credible bug the suite misses. State tests added, extended and
    removed. Explain adds-only growth in mature areas.

Reviewers cite the missed behavior and smallest useful assertion. For
uncertain coverage try a deliberate fault in a disposable copy. For tiers,
runtime and growth see [suite discipline](references/suite-discipline.md).
Use [condensation classification](references/condensation-classification.md)
before removing tests.
