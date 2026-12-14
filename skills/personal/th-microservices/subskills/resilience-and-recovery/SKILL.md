---
name: resilience-and-recovery
description: >
  Standards for system-level resilience, failover and disaster recovery:
  DNS/mesh propagation windows, LIFO stack-ordered startup and shutdown,
  recovery thundering-herd defense, eliminating half-committed state,
  zero-downtime topology, dependency criticality, RPO/RTO and fast rollback.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Resilience & Recovery

Apply during architecture design, failover planning, and review of multi-step
writes, topology, and disaster recovery. Most items are strong defaults per
[microservices-bar](../microservices-bar/SKILL.md); **eliminating
half-committed state is a hard safety floor**.

## Zero Half-Committed State (Hard Safety Floor)

Designs that leave split-brain or half-committed state requiring manual
production-database write access to repair are unacceptable.

- **Single-transaction atomicity first.** Keep single-service invariants inside
  one ACID transaction; eliminate dual writes across DB + broker/webhook using
  a transactional outbox or CDC ([contracts-and-data](../contracts-and-data/SKILL.md)).
- **Explicit state machines & automated reconciliation.** When a workflow spans
  multiple services or datastores, model intermediate states durably
  (`PENDING` → `RESERVED` → `CONFIRMED` / `COMPENSATED`), persist transitions
  around remote calls, pair with idempotent forward-recovery or compensating
  sagas ([service-runtime](../service-runtime/SKILL.md)), and run an
  **automated reconciler/sweeper** that detects stuck records past a deadline
  and drives them to a terminal state without human DB intervention.
- **Crash-point audit.** Walk every multi-step write and ask: *"If the pod
  receives `SIGKILL` between step A and step B, what state remains and what
  code heals it automatically?"*

## Network, DNS & Mesh Propagation

- **Never assume instant endpoint cutover.** During failovers, migrations, or
  blue/green flips ([service-runtime](../service-runtime/SKILL.md)), account
  for DNS TTLs, OS/runtime DNS caches, long-lived HTTP/2 or gRPC connection
  pools ([client-resilience](../client-resilience/SKILL.md)), and Envoy/mesh
  xDS convergence lag.
- **Drain across the full propagation window.** Keep old endpoints alive and
  draining through the worst-case propagation window plus max in-flight
  duration. Use intentional short DNS TTLs (or L7 mesh endpoint discovery plus
  pool `max_conn_lifetime`), and verify client convergence in telemetry before
  teardown.

## Stack-Ordered Startup & Shutdown (LIFO)

- **Startup (bottom-up):** Datastores and message brokers first → foundational
  internal services → API/edge services → enable ingress/LB traffic last only
  after readiness probes pass.
- **Shutdown (top-down / LIFO):** Drain ingress/LB traffic first → drain
  stateless API/edge services → drain async consumers and background workers →
  shut down message brokers and databases **last** so in-flight commits,
  graceful drains ([service-runtime](../service-runtime/SKILL.md)), and outbox
  flushes never hit a dead datastore.
- **Boot-order jitter tolerance.** Pair ordered orchestration with bounded
  startup probes and jittered connect backoff so brief dependency startup skew
  recovers cleanly instead of crash-looping permanently.

## Recovery Thundering-Herd Defense

Protect recovering services, datastores, and caches from immediate re-collapse:

- **Jitter every timer.** Apply jitter to retry backoffs, reconnect loops,
  cache TTLs, and periodic syncs ([client-resilience](../client-resilience/SKILL.md)).
- **Gate returning load.** Combine client retry budgets and half-open circuit
  probes with Envoy slow-start / weighted traffic ramp-up
  ([envoy-and-edge](../envoy-and-edge/SKILL.md)) and strict server load
  shedding ([service-runtime](../service-runtime/SKILL.md)).
- **Protect cold caches & throttle replay.** Use singleflight on cache misses
  ([caching](../caching/SKILL.md)), and rate-limit consumer backlog replay from
  queues/buffers after an outage so catch-up does not starve live traffic.

## Zero-Downtime Topology, Criticality & Rollback

- **Absorb faults without client downtime.** Spread replicas across failure
  domains with pod disruption budgets and `N+1` headroom; leverage Envoy active
  health checks, outlier detection, and zone-aware spillover; insert durable
  message buffers between producers and non-interactive downstream consumers so
  downstream maintenance causes zero producer downtime; use read replicas
  (accounting for replication lag and RYOW) for read-heavy paths.
- **Classify dependency criticality up front.** Label each dependency
  **critical** (fail closed—e.g., auth, ledger) vs. **soft/auxiliary** (degrade
  gracefully—e.g., recommendations, enrichment, analytics) so a soft outage
  never breaks a core path.
- **Tested RPO/RTO & fast rollback.** Define target RPO and RTO for stateful
  tiers and exercise restores/failovers periodically—untested recovery is
  unproven. Favor fast rollback over fixing forward: preserve `N`/`N-1`
  compatibility, gate risky changes behind runtime kill-switches, and never
  pair destructive schema/data drops with new behavior in the same release.
