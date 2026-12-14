---
name: service-runtime
description: >
  Standards for designing or reviewing microservice runtime behavior:
  idempotency, pure functions, multi-pod/multi-region readiness, async
  concurrency, DB query cancellation, load shedding, health probes, graceful
  shutdown, multi-pod background jobs, async consumers and rollout discipline.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Service Runtime

Apply during design and review of server execution, scaling, lifecycle,
background workers, consumers, and version rollouts. These are strong defaults;
deviate intentionally with a documented constraint per
[microservices-bar](../microservices-bar/SKILL.md).

## Idempotency, Purity & Multi-Pod Readiness

- **Idempotency is king; prefer pure functions.** Separate pure domain logic
  from I/O and state transitions. Design endpoints to be naturally idempotent
  (deterministic transitions, upserts) wherever possible. When accepting client
  idempotency keys on mutations, atomically record `(key, request_fingerprint,
  response)` with a bounded TTL: replay the stored response on identical
  retries and reject (`409`/`422`) when the same key is reused with a
  mismatched payload.
- **Avoid single-pod or single-region lock-in.** Do not rely on authoritative
  in-memory session/workflow state, local-disk durability, in-process locks,
  local monotonic counters, or cross-region wall-clock ordering (prefer UUIDv7
  or logical/optimistic versions). Use consistent routing such as Envoy
  ring-hash ([envoy-and-edge](../envoy-and-edge/SKILL.md)) only for soft cache
  affinity, never hard correctness.

## Concurrency, Cancellation & Load Protection

- **Match the runtime concurrency model.** Never block an async event loop with
  synchronous I/O, blocking DB drivers, or heavy CPU (offload to bounded worker
  pools). Cap thread pools, task queues, and DB pools; isolate slow operations
  so one degraded dependency cannot trigger worker exhaustion across healthy
  routes.
- **Propagate cancellation into downstream calls and DB queries.** Carry client
  disconnects and remaining request deadlines all the way into outbound RPCs
  and database queries (`statement_timeout`, driver query cancellation) so
  servers stop burning CPU, connections, and locks on already-abandoned queries.
  Cancel reads and pre-commit work immediately; use bounded detached contexts
  only for mandatory post-commit audit or cleanup.
- **Apply backpressure, rate limiting and load shedding.** Enforce per-caller
  or per-tenant rate limits (at [envoy-and-edge](../envoy-and-edge/SKILL.md) or
  service tier) and cap in-flight concurrency/queue depth. When saturated, shed
  excess load fast (`429` with `Retry-After` or `503`)—preserving interactive
  traffic over batch—instead of letting unbounded queues drive every caller to
  timeout.

## Lifecycle, Config, Background Jobs & Consumers

- **Startup fail-fast & rotatable config/secrets.** Validate required config,
  schema invariants, and critical wiring at boot before marking readiness so
  misconfiguration never waits for live traffic. Keep artifacts
  environment-agnostic and handle secret/certificate rotation cleanly without
  hard crashes.
- **Separate health probes & drain gracefully.** Keep **liveness** strictly
  local to the process (do not check external DBs/services in liveness, or a
  downstream blip will restart-loop the fleet); place dependency checks on
  **readiness** only for dependencies critical to serving traffic (prefer
  lightweight/cached checks so a brief DB blip does not blackhole degradable
  endpoints or hammer a struggling DB), and use **startup** probes for slow
  boots. On `SIGTERM`, flip readiness immediately, allow LB/Envoy endpoint
  drain delay, finish in-flight work within the grace period, close pools, and
  flush telemetry.
- **Coordinate multi-pod background work.** Do not run uncoordinated in-process
  cron loops, sweepers, or outbox relays assuming one replica. Use atomic
  leases with TTL, `SELECT ... FOR UPDATE SKIP LOCKED`, or an external
  scheduler, and isolate background/batch worker pools from interactive traffic.
- **Harden async consumers.** Design queue/topic consumers for at-least-once
  and out-of-order delivery (idempotent deduplication + version/monotonic
  guards). Bound retries with backoff and route unrecoverable poison-pill
  messages to a **Dead Letter Queue (DLQ)** with structured error context
  instead of wedging a partition. Pause or throttle intake rather than
  buffering unbounded batches in memory.

## Release & Rollout Discipline

- **Select the rollout mode by risk:**
  - **Rolling upgrades** *(default for stateless, `N`/`N-1`-compatible
    changes)*: enforce readiness gates, drain delays, pod disruption budgets,
    and bounded surge/unavailability.
  - **Canary releases** *(risky logic, performance, or routing changes)*: route
    a small weighted traffic slice (e.g., 1–5% via Envoy), compare RED, tail
    latency, and saturation ([telemetry-and-tracing](../telemetry-and-tracing/SKILL.md))
    against baseline, and auto-abort/rollback on regression.
  - **Blue/Green releases** *(when mixed-version coexistence is hazardous or
    instant cutover/revert is required)*: warm and verify the new fleet dark,
    flip LB/Envoy routing respecting propagation windows
    ([resilience-and-recovery](../resilience-and-recovery/SKILL.md)), and keep
    the prior fleet warm for rapid revert before teardown.
- **Preserve mixed-version (`N`/`N-1`) coexistence.** Keep interfaces and DB
  schemas ([contracts-and-data](../contracts-and-data/SKILL.md)), queued/outbox
  payloads, and shared cache keys ([caching](../caching/SKILL.md)) mutually
  compatible across adjacent versions so rolling upgrades, canaries, and
  rollbacks do not break live requests.
- **Decouple deploy from release & gate on telemetry.** Put risky behavioral
  changes behind runtime feature flags or kill-switches; gate rollout stages on
  real error, latency, and saturation signals rather than pod `Running` status;
  track client version adoption before retiring old paths.
