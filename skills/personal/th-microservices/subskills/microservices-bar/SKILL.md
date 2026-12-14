---
name: microservices-bar
description: >
  Standards anchor for designing or reviewing a microservice or service client
  end to end, reconciling trade-offs across distributed-system principles, and
  judging intentional opt-outs.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Microservices Bar

Use this standards reference during **design phases** and **architecture or
code reviews** of distributed services and clients. Pair with `/th-engineering`
(`engineering-bar`) for general code correctness, testing and implementation
execution. Local project doctrine and service specs take precedence over these
defaults.

## Strong Defaults & Intentional Opt-Out

Treat these principles as **strongly encouraged defaults, not compulsory
rules**. Bypassing a default is valid when justified by concrete constraints
such as backward compatibility, extreme latency/throughput goals, tight
bandwidth/memory budgets, or legacy partner behavior.

- **Expected discipline:** Deviate intentionally, not accidentally. Record
  (1) the governing constraint, (2) the risk or trade-off accepted, and
  (3) any compensating control or scope boundary (code comment, ADR, or spec).
- **Hard safety floors** (resist casual opt-out): never accept designs that
  create half-committed/split-brain state requiring manual production-database
  cleanup; never leak credentials or sensitive payloads into telemetry; keep
  review passes strictly read-only.

## Default Microservice Biases

Protect state integrity and failure isolation first. When alternatives satisfy
the same contract, prefer the simpler, stateless, infrastructure-leveraged
design that fails visibly and recovers automatically.

1. **Harden outbound clients** ([client-resilience](../client-resilience/SKILL.md)).
   Set explicit timeouts and remaining-deadline propagation, retry only
   idempotent calls with jittered exponential backoff and retry budgets, reuse
   pooled connections, respect rate limits, isolate blast radius with bulkheads
   and circuit breakers, and drain response bodies on every path.
2. **Build pure, multi-pod-ready services** ([service-runtime](../service-runtime/SKILL.md)).
   Prefer pure functions and idempotent operations, avoid single-pod or
   single-region assumptions, match concurrency to the runtime to prevent
   worker exhaustion, cancel abandoned downstream/DB work, shed overload fast,
   separate liveness from readiness, and ship via disciplined rolling, canary
   or blue/green releases.
3. **Leverage the proxy/edge layer** ([envoy-and-edge](../envoy-and-edge/SKILL.md)).
   Offload generic authN/verified identity, compression, L7 load balancing,
   ring-hash soft affinity, outlier detection and ingress limits to Envoy or
   load balancers instead of rebuilding them per service. Assign retry
   ownership to one layer per hop.
4. **Bound contracts, queries and data ownership** ([contracts-and-data](../contracts-and-data/SKILL.md)).
   Avoid `SELECT *` and "all data for all entities"; serve bounded paginated
   IDs, deep single-entity reads, or bounded batch-by-ID (no N+1). Emit
   retry-safe structured errors, pair tolerant readers with explicit versioning
   and expand-and-contract evolution, keep datastore ownership private, and
   eliminate silent dual writes via transactional outbox/CDC.
5. **Earn every cache and contain its state** ([caching](../caching/SKILL.md)).
   Default to no cache; fix bad queries first. Choose one deliberate caching
   tier with finite jittered TTL, versioned shared keys, singleflight,
   intentional opt-out semantics, and visible cache telemetry.
6. **Make cross-service hops attributable and bounded** ([telemetry-and-tracing](../telemetry-and-tracing/SKILL.md)).
   Propagate UUIDv7 session IDs and distributed traces, emit caller attribution
   headers only on trusted intranet hops (separate from authZ), log structured
   context, and keep unbounded IDs strictly out of metric labels.
7. **Design for propagation lag and self-healing recovery** ([resilience-and-recovery](../resilience-and-recovery/SKILL.md)).
   Account for DNS/pool/mesh propagation windows, start bottom-up and shut down
   top-down (LIFO), defend recovering tiers against thundering herds, classify
   critical vs. degradable dependencies, test RPO/RTO recovery, preserve fast
   rollback, and eliminate half-committed state.

## Applying the Bar in Design

Before implementation, load the specialty subskills that match the design's
risk surface and settle:
- **Boundaries & shape:** data ownership, query cardinality, pagination/batch
  caps, contract version strategy, and what Envoy owns vs. application code.
- **Failure & load:** dependency criticality (fail-closed vs. degrade),
  timeouts/deadlines, retry & idempotency ownership, load shedding, and
  whether caching is earned (default: no).
- **Crash & release invariants:** walk every multi-step write for `SIGKILL`
  crash points (confirm automated reconciliation), check `N`/`N-1` mixed-version
  compatibility, pick the rollout mode, and record any documented opt-outs.

## Applying the Bar in Review

Keep review strictly read-only. Inspect handlers, clients, queries, proxy
configs, and deployment/schema changes against the relevant subskills.

- For each supported finding report: location, failure trigger, impact,
  severity, confidence, and smallest correction.
- Classify findings cleanly into **(a) hard safety & correctness hazards**
  (half-committed state, credential or internal-metadata leaks, duplicate
  non-idempotent mutations, stale-cache write corruption, unbounded
  queries/exhaustion), **(b) undocumented deviations from strong defaults**,
  and **(c) acknowledged opt-outs** (verify the compensating control holds; do
  not nag documented trade-offs).
- A clean verdict names the surfaces checked and any assumptions or gaps that
  could not be verified from the available artifacts.
