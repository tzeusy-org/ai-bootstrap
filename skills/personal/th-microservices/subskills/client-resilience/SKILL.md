---
name: client-resilience
description: >
  Standards for designing or reviewing outbound microservice and database
  clients: retries with jitter, idempotency keys, connection pooling, rate
  limits, defensive failure handling, bulkheads, payload draining, timeouts
  and deadline propagation.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Client Resilience

Apply during design and review of outbound HTTP, RPC, SDK, and database
clients. These are strong defaults—circumvent intentionally with a documented
constraint (e.g., backward compatibility, extreme latency or bandwidth limits)
per [microservices-bar](../microservices-bar/SKILL.md).

## Timeouts, Deadlines & Cancellation

- **Set explicit timeouts on every remote call and query.** Never rely on
  unbounded/infinite client defaults. Separate connect timeout, per-attempt
  timeout, and overall request deadline.
- **Propagate remaining deadlines.** Pass remaining time budget downstream
  (e.g., gRPC deadlines, deadline headers, request context) rather than
  resetting a fresh full timeout at every hop. Skip outbound calls and stop
  retrying once remaining budget cannot realistically succeed.
- **Propagate cancellation.** Cancel in-flight outbound RPCs and DB queries
  when the inbound caller disconnects or the process shuts down so downstream
  tiers stop burning CPU and locks on orphaned work.

## Retries, Backoff & Idempotency

- **Retry only idempotent calls on transient failures.** Limit automatic
  retries to safe reads, naturally idempotent writes, or mutations carrying an
  explicit idempotency key, and only on retryable errors (transient network
  faults, `429`, `502`/`503`/`504`, gRPC `UNAVAILABLE`/`RESOURCE_EXHAUSTED`).
  Avoid blind retries on `400`/`401`/`403`/`404`/`409`/`422`.
- **Always use exponential backoff with jitter.** Use full or decorrelated
  jitter to prevent thundering herds—avoid tight retry loops or fixed
  intervals. Bound total retries by both max attempts and remaining deadline.
- **Idempotency key lifecycle & unknown timeouts.** Generate the idempotency
  key **once before the retry loop** and reuse that exact key across attempts
  (never mint a fresh key per attempt). On timeout of a non-idempotent write
  lacking server idempotency, treat the outcome as **unknown**—reconcile via a
  status read or surface ambiguity instead of retrying blindly.
- **Retry budgets & single-layer ownership.** Cap retries as a small share of
  total traffic (retry budget) so retries do not multiply load during an
  outage. Assign retry ownership to *one* layer per hop (app client or
  [envoy-and-edge](../envoy-and-edge/SKILL.md), never both).

## Connection Pooling & Payload Hygiene

- **Prefer shared, pooled clients and connections.** Reuse HTTP keep-alive /
  HTTP/2 pools, gRPC managed channels, and DB connection pools across requests
  rather than constructing fresh clients or connections per call.
- **Bound pools and allow rebalancing.** Set `max_conns`, `max_idle`,
  `idle_timeout`, and `max_conn_lifetime` (or delegate L7 balancing to
  [envoy-and-edge](../envoy-and-edge/SKILL.md)) so long-lived HTTP/2 or gRPC
  connections rebalance across scaled/rotated pods and refresh DNS entries.
- **Bound payloads and drain every response.** Cap response sizes or stream
  large transfers instead of buffering unbounded bodies in memory. Always
  drain and close response bodies on every path—including non-2xx errors—or
  pooled connections will silently leak.

## Rate Limits, Failure Modes & Blast-Radius Isolation

- **Respect upstream rate limits.** Honor `429 Too Many Requests`,
  `Retry-After`, and quota-reset headers (preferring the server's backoff hint
  over a shorter local schedule). Pace bulk, batch, and background callers
  proactively with client-side rate/concurrency caps so batch jobs do not
  starve interactive traffic.
- **Handle failure modes up front (defensive programming).** Before integrating
  a remote call, enumerate its failure modes (connect failure, timeout/unknown
  outcome, `429`/overload, `5xx`, partial failure, malformed/unexpected schema,
  oversized body) and decide explicitly per mode: retry, fail fast, degrade
  per contract (align with dependency criticality in
  [resilience-and-recovery](../resilience-and-recovery/SKILL.md)), or isolate.
- **Isolate blast radius.** Cap in-flight concurrency per downstream dependency
  (bulkhead/semaphore) so one slow service cannot exhaust the caller's threads,
  workers, or connections. Use a circuit breaker to fail fast during sustained
  failure/timeout spikes and probe recovery gradually (half-open).

## Cross-Cutting Client Standards

- Query cardinality, pagination, N+1 bans & tolerant-reader parsing:
  [contracts-and-data](../contracts-and-data/SKILL.md).
- Client-side caching bounds & singleflight:
  [caching](../caching/SKILL.md).
- UUIDv7 session ID, intranet caller attribution headers & client metrics:
  [telemetry-and-tracing](../telemetry-and-tracing/SKILL.md).
