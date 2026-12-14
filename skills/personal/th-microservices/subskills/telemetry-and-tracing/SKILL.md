---
name: telemetry-and-tracing
description: >
  Standards for instrumenting cross-service observability: UUIDv7 session
  correlation IDs, intranet-only caller attribution headers, Envoy sidecar
  delegation, distributed trace propagation and enrichment, structured logging
  and low-cardinality client/server metrics.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Telemetry & Tracing

Apply during design and review of how clients and services emit correlation
metadata, distributed traces, structured logs, and metrics. (Live backend
queries and alert triage belong to the environment's observability tooling.)
Strong defaults apply per [microservices-bar](../microservices-bar/SKILL.md);
never leak credentials or sensitive payloads.

## Self-Identifying Correlation & Caller Attribution

- **Propagate a UUIDv7 session/correlation ID.** Attach a time-ordered UUIDv7
  session ID at the edge or originating client and forward it across every
  service hop so server-side logs and traces reconstruct the full request tree.
  Treat it as complementary to W3C `traceparent` / OpenTelemetry trace context
  when present.
- **Attach caller attribution on trusted intranet hops only.** Include
  `application` (service name), `username` (principal), and `hostname` on
  internal east-west calls to simplify triage and caller accountability. Never
  leak internal hostnames, usernames, or private topology headers to untrusted
  external/third-party egress (opaque correlation IDs such as UUIDv7 may cross
  external boundaries when useful for webhook or partner troubleshooting).
- **Delegate to Envoy / sidecars when supplied.** If a service mesh or Envoy
  sidecar reliably injects standard trace or caller metadata, rely on it
  instead of duplicating it in application code. Keep self-asserted attribution
  headers distinct from cryptographically verified authorization identity in
  [envoy-and-edge](../envoy-and-edge/SKILL.md).

## Distributed Tracing

- **Preserve propagation across all boundaries.** Carry trace context and the
  UUIDv7 session ID across HTTP/gRPC hops, async executors, worker pools, and
  message queues/outbox relays so traces do not break at async handoffs.
- **Enrich with high-signal, bounded attributes.** Add concise diagnostic
  context to spans: logical operation, client/app ID, `cache=hit|miss|bypass`
  ([caching](../caching/SKILL.md)), retry attempt, error class, and key domain
  identifiers. Avoid attaching full request/response bodies, large collections,
  raw SQL with sensitive literals, or noisy per-loop spans.

## Structured Logging

- **Emit structured logs anchored on correlation identity.** Use JSON or typed
  key-value logs—not unstructured printf text—carrying a consistent envelope on
  every request log: **UUIDv7 session ID**, trace/span ID, client/application
  ID, caller principal (when present), logical operation, latency, and
  outcome/error cause.
- **Protect sensitive data (hard safety floor).** Exclude credentials, bearer
  tokens, secrets, cookies, and unredacted PII/payload dumps from logs, spans,
  and error messages.

## Low-Cardinality Metrics (Client & Server)

- **Client-side dependency metrics.** Measure latency histograms, outcome and
  error classes, retry counts, timeouts, and circuit-breaker trips from the
  *client's* perspective ([client-resilience](../client-resilience/SKILL.md))—
  servers cannot observe DNS, TLS, connect, or dropped-packet failures. Tag
  only by `dependency` and `operation`.
- **Server-side RED & saturation metrics.** Expose Request rate, Error rate by
  class, and Duration histograms, plus saturation signals (worker/thread/DB
  pool utilization, queue depth, cache hit ratio, load-shed counts) tagged by
  bounded labels (`route`/`operation`, `status_class`, `dependency`).
- **Keep unbounded values out of metric labels.** UUIDv7 session IDs, user IDs,
  entity IDs, hostnames, and raw URLs with path parameters belong strictly in
  structured logs and traces, never in metric labels.
