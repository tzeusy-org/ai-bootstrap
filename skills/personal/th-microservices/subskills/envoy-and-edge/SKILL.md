---
name: envoy-and-edge
description: >
  Standards for deciding what Envoy, sidecars and load balancers should own
  vs. application code: authentication and verified identity, compression,
  L7 load balancing, ring-hash routing, ingress limits, edge caching and
  single-layer retry ownership.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Envoy & Edge Offload

Apply during architecture design and review when deciding whether a capability
belongs in Envoy / the load-balancer tier or in application code. Leverage
low-effort infrastructure wins instead of duplicating transport mechanics in
every service. Strong defaults apply; circumvent deliberately with a documented
constraint per [microservices-bar](../microservices-bar/SKILL.md).

## Ownership Boundary: Proxy vs. Application

| Offload to Envoy / Load Balancer | Keep in Application Code |
|---|---|
| TLS/mTLS termination, JWT/SPIFFE authN, stripping untrusted auth headers and minting verified identity headers | Fine-grained domain authZ (e.g., resource ownership, tenant business rules) |
| Response/request compression (`gzip`, `brotli`, `zstd`) | Domain payload shaping and projection choices |
| L7 load balancing (`least_request`, **ring-hash** consistent routing), active health checks, outlier detection, zone-aware spillover, slow-start ramp | Business-level routing invariants that must survive pod remapping |
| Coarse per-caller/per-route rate limits and ingress body/header size bounds | Semantic query/batch bounds and DB budgets ([contracts-and-data](../contracts-and-data/SKILL.md)) |
| Edge HTTP caching for cleanly cacheable read payloads ([caching](../caching/SKILL.md)) | Domain freshness rules, write-path invariants, and cache-key business semantics |
| Standard trace-header injection/propagation and sidecar identity metadata | Application-level UUIDv7 session correlation when not sidecar-provided ([telemetry-and-tracing](../telemetry-and-tracing/SKILL.md)) |

## Verified Identity vs. Attribution Headers

- **Prefer edge-verified cryptographic identity for authZ.** Strongly prefer
  cryptographically verified identity (mTLS/SPIFFE certificates, validated JWT
  claims) handled at the Envoy or load-balancer layer rather than rebuilding
  verification logic inside each application.
- **Sanitize ingress identity headers.** Strip any client-supplied copies of
  internal trusted-identity headers at the edge before minting verified headers
  downstream so callers cannot spoof identity.
- **Separate telemetry attribution from authZ.** Treat self-asserted intranet
  caller headers (`application`, `username`, `hostname` in
  [telemetry-and-tracing](../telemetry-and-tracing/SKILL.md)) as observability
  attribution rather than authorization proof. Simpler intranet trust models
  remain a valid documented opt-out where risk allows. Pair with
  least-privilege per-service DB and infrastructure credentials.

## Retries, Timeouts & Ring-Hash Discipline

- **Single-layer retry ownership.** Assign retries to *one* layer per hop—either
  Envoy route config or the app client ([client-resilience](../client-resilience/SKILL.md)),
  never both. Stacked retries turn transient slowness into multiplicative
  (`N × M`) retry storms. Prefer Envoy for stateless transport retries on safe
  reads (`connect-failure`, `refused-stream`, idempotent `503`); prefer the app
  client when domain semantics govern retries (idempotency-keyed writes,
  `Retry-After` parsing, or unknown-outcome reconciliation).
- **Restrict proxy retries to safe routes.** Enable Envoy automatic retries
  only on idempotent routes/methods and safe retry conditions (e.g.,
  `connect-failure`, `refused-stream`, or idempotent `503`); do not auto-retry
  non-idempotent mutations at the proxy layer.
- **Align timeouts across layers.** Coordinate Envoy route timeouts with caller
  deadlines and server/DB timeouts ([service-runtime](../service-runtime/SKILL.md))
  so the proxy neither aborts valid work prematurely nor holds connections open
  past the caller's deadline.
- **Ring-hash is soft affinity only.** Consistent ring-hash routing delivers
  major hit-rate wins for bounded in-process caches ([caching](../caching/SKILL.md))
  with minimal effort, but pods still scale and restart—never rely on ring-hash
  stickiness for data correctness or single-pod state.

## Valid Opt-Out Signals

Bypassing proxy offload can be justified for ultra-low-latency direct peering
where an extra proxy hop misses SLO, custom non-HTTP/gRPC binary protocols, or
tight specialized compression/bandwidth constraints—record the benchmark or
protocol constraint explicitly.
