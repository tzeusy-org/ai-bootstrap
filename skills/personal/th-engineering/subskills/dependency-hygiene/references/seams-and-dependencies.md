# Seams and dependencies

A seam is a place where a dependency can change or be substituted without
changing its caller. Decide what the boundary must protect today.

| Dependency | Boundary | What establishes behavior |
|---|---|---|
| Owned code in one process | Call directly unless a real policy or ownership boundary requires separation. | Exercise the public behavior with real collaborators. |
| Storage or infrastructure | Supply configuration or a client at construction. Keep storage assumptions near the implementation. | Use a disposable instance or a substitute faithful to the property under test. |
| Owned remote service | Define what the caller needs and isolate the transport. | Exercise caller behavior with controlled responses. Check the adapter against the service contract. |
| External API | Translate the operations, failures and constraints the caller uses. Keep volatile provider details local. | Verify the protocol on approved fixtures or a sandbox, and identify any unverified provider behavior. |

## The deletion test

Imagine removing the layer. Trace where validation, error translation,
retry policy, ownership or coupling would move. If callers gain no burden
and no guarantee changes, remove the pass-through when in scope. If the
same logic leaks into callers or a rule loses its enforcement point, keep
that responsibility behind a narrow interface.

A single adapter mapping a provider conflict to a domain error can earn
its place. A second layer exposing the same parameters, errors and timing
as the first needs its own justification. Prefer named operations such as
`reserve(id)` when they hide a real contract. Avoid wrapping a stable
library solely because a replacement might appear someday.

## Test the property the caller relies on

Distinguish how the caller reacts from what the dependency guarantees.
A fake returning a conflict can prove the caller surfaces it. To prove
conditional creation under contention, use a faithful store, race two
writers and inspect both results and the winning content. A temporary
file that overwrites by default cannot establish that guarantee.

For test placement see the [mock ladder](../../test-rigor/references/suite-discipline.md#the-mock-ladder).
