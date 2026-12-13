# Interface Semantics Card

The fixed vocabulary for documenting an interface's behavioral contract —
what a caller must know that the signature cannot say. A card is a few
labeled lines placed **adjacent to the interface** (docstring, OpenAPI
`description`, CLI help text, header comment), never in a distant prose doc.

Cards are contract-level by construction: every line states something a
caller can observe, so a behavior-preserving refactor cannot invalidate one.
When behavior changes, the card changes in the same commit (engineering-bar
bias 7). A wrong card is worse than none.

## Fields

| Field | States | Example values |
|---|---|---|
| `Side effects` | Everything beyond the return value: writes, emits, deletes, external calls. | `inserts into orders; emits OrderPlaced` · `none (pure)` |
| `State` | What it holds, caches, or depends on across calls. | `stateless` · `reuses the last cursor` · `reads config at startup` |
| `Idempotency` | Whether a retry is safe, and what makes it so. | `yes — keyed by request_id` · `no — caller must dedupe` |
| `Failure` | Error modes a caller must handle; partial-failure behavior. | `409 on duplicate; transactional — no partial writes` · `best-effort; may partially apply` |
| `Concurrency` | Only when it matters: thread-safety, ordering, locking. | `not thread-safe; callers serialize` · `safe for concurrent readers` |

Rules:

- One line per field; if a line needs a paragraph, the interface — not the
  doc — probably needs simplification.
- `Side effects` and `Idempotency` are mandatory for anything that mutates
  state or crosses a process boundary. `none (pure)` is a valuable answer —
  a promise, not filler.
- Omit a field only when genuinely inapplicable. When a caller might
  reasonably wonder, an explicit `none` beats omission.
- No internals: name what is observable (tables, events, error codes,
  retry keys), not which helper performs it.

## Which interfaces get a card

Prioritize process boundaries, state changes and operations that can be
retried. Document exported functions where their behavior would otherwise
be unclear. Skip boilerplate for trivially pure functions and private details.

## Placements

Docstring:

```python
def place_order(req: OrderRequest) -> OrderId:
    """Create an order from a validated request.

    Side effects: saves an order and queues an OrderPlaced event in one transaction.
    State: retains request IDs for 24 hours.
    Idempotency: identical retries within that window return the original OrderId.
    Failure: raises DuplicateOrder for a conflicting payload within the window.
        On timeout the outcome is unknown. Retry with the same request ID.
    """
```

OpenAPI `description` (renders as prose in doc sites):

```yaml
post:
  summary: Place an order
  description: |
    Side effects: saves an order and queues an event atomically.
    State: retains request keys for 24 hours.
    Idempotency: identical retries with the same Idempotency-Key return
      the original order within that window.
    Failure: 409 on conflicting key reuse within the window.
      After a timeout retry with the same key within that window.
```

CLI help / header comment: same labeled lines, same order.
