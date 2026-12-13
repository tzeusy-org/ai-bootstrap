# Suite discipline

Use for suite design, runtime, growth or consolidation. Individual tests
follow [test-rigor](../SKILL.md).

## Tiers

Follow project terminology and budget. Make each tier independently
selectable by layout or marker. A scoped run should produce the same
answers as the full run. Check for order dependence, shared mutable state
and leaked resources when it does not.

| Tier | Scope | Environment |
|---|---|---|
| Unit | Public behavior of a function or module | Fast, deterministic, no network. Enforce isolation with a socket guard when applicable. |
| Component | One component through its public interface | Controlled dependencies or local services, fast enough for frequent feedback. |
| Integration | Contracts between components or an end-to-end flow | Faithful test infrastructure with isolated state and cleanup. |

## The mock ladder

Choose the cheapest faithful environment for the specific claim. Start
with real in-process logic. For infrastructure prefer a disposable instance
or a local substitute with the necessary semantics. A local directory can
exercise file contents but says little about remote conditional writes.
Use a dedicated test service for behavior that depends on the actual
protocol. Respect access, data, cost and network limits.

Use a fake at an owned boundary for caller behavior, or a narrow mock to
force a specific condition such as a timeout. Control clocks for deterministic
time tests. Check adapters separately against their real contract. See
[seams and dependencies](../../dependency-hygiene/references/seams-and-dependencies.md)
when setup requires mocking deep internals.

## Run discipline

Iterate on the affected subset. After moving or deleting tests verify
collection and compare expected cases. A successful run with the wrong
selection can hide lost coverage. Use the
[placement table](../../ci-discipline/SKILL.md#decide-where-the-broad-gate-runs)
for the final gate. For example, in a pytest project, set `TEST_PATH` to
the affected tests and `LOG` to a private scratch file. Preserve failures
when capturing verbose output.

```bash
pytest -q -x --tb=short "$TEST_PATH"
pytest --collect-only -q >"$LOG" 2>&1 || { rc=$?; tail -40 "$LOG"; exit "$rc"; }
tail -1 "$LOG"
```

## Growth governance

- Search for existing coverage, fixtures and factories. Extend the nearest
  check before adding a new one. Cite the scenario, invariant or bug in
  the test or its existing provenance system.
- State additions, extensions and removals. Explain new cases in a mature
  area. Follow the project's test budget. For a runtime complaint, measure
  elapsed time and the critical path before drawing conclusions from count.
- For pure logic, consider properties that check a meaningful invariant
  over diverse inputs. Keep explicit examples for subtle boundaries.
- Get human review of changed snapshot expectations or assert the
  contract directly. Regeneration alone establishes no expectation.

## Coverage and mutation checks

Respect project coverage thresholds. Inspect missed behavior even when
line coverage is high. For a questionable assertion, try a plausible
fault in an isolated copy or use the project's mutation tool on the
affected module. Check whether a surviving change alters a real outcome
before treating it as a gap. Equivalent mutations need no new test.

## Condensation

Revisit fast-growing suites periodically. Choose the cadence from growth
and maintenance cost. Preserve each distinct guarantee.

1. Establish the baseline by domain, collected cases and runtime. If the
   problem is queue wait, start with [CI discipline](../../ci-discipline/SKILL.md).
2. Classify candidates with the [keep, rewrite or delete guide](condensation-classification.md).
   Coverage contexts and duplicate setup can locate candidates. Compare
   the assertions and failure conditions before deciding.
3. In a review, report the proposed changes and coverage that must survive.
   When implementing, verify replacements before removing old checks.
   Recollect, exercise affected tiers and compare against the baseline.
   Account for what was removed and where each unique guarantee now lives.
