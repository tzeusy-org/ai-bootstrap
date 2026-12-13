# Condensation classification

Use during the classification step of [suite discipline](suite-discipline.md).
Shrink maintenance cost while preserving every distinct guarantee.

## Keep, rewrite or delete

Identify the input, the contract, the failure the test detects and the
boundary it observes. A test that covers the same lines may protect a
different outcome. Classify individual assertions in mixed tests.

| Evidence | Decision |
|---|---|
| Only check of a real outcome, invariant, regression or supported interface | Keep. This includes exact strings or ordering when consumers rely on them. |
| Valuable behavior pinned through private details, an unfaithful substitute or incidental text | Rewrite at the supported boundary. Show the replacement detects the same defect before removing the original. |
| Another check detects the same defect under equivalent conditions | Consolidate or remove the redundant check. Keep distinct inputs or failure modes that matter. |
| Only checks internal wiring or repeats a configured answer, with no contractual consequence | Remove the assertion. Keep any independent behavioral proof. |
| Intent or overlap unclear | Keep while investigating. Look up the caller, spec or original regression. |

A short helper, a small test or a subset of covered lines is a lead for
investigation. Before deleting a candidate, name the surviving check and
why it would fail on the same bug, or establish that no behavior was
protected. When uncertain, compare the checks against the same controlled
fault in isolation.

## Is the interaction itself required?

Remove the call assertion in thought. Could a required effect, count or
absence now be wrong with every surviving assertion green?

- A documented limit of one outgoing request needs a count at that
  boundary. If only the returned messages matter, a call to a private
  fetch helper with a particular batch size is incidental.
- A denied request may require both an error and proof that nothing was
  sent. A test asserting the error alone misses a send followed by failure.
- Three attempts demonstrate a count. To prove a retry schedule, observe
  intervals using a controlled clock. To prove idempotent storage, read
  final state after replay.

## Match precision to the promise

For a schema, assert the specified fields, types and required constraints.
Add an exact value, count or order only where promised. Keep the exact
diagnostic of a machine-readable CLI. Prefer a stable error code for a
human explanation whose wording may change. Avoid turning “returns a list”
into a requirement that the list be nonempty.

Verify collection and run the affected tests after consolidation. Report
any remaining uncertainty and the test delta.
