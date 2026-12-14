---
name: contracts-and-data
description: >
  Standards for designing or reviewing microservice APIs, query patterns,
  pagination, N+1 prevention, structured error taxonomies, schema versioning,
  expand-and-contract evolution, data ownership and transactional outbox.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Contracts & Data Boundaries

Apply during design and review of APIs, RPC/HTTP schemas, SQL/ORM query
patterns, error contracts, database ownership, and event publication. Strong
defaults apply; record intentional opt-outs with their constraint and risk per
[microservices-bar](../microservices-bar/SKILL.md).

## Sensible Query & API Cardinality Shapes

- **Explicit projections and indexed access.** Avoid `SELECT *` and unbounded
  field projections (protects against schema bloat, wasted serialization/I/O,
  and unexpected column additions). Filter and sort on **indexed columns**; do
  not expose arbitrary unindexed ad-hoc queries on OLTP hot paths.
- **Cardinality shape rule (both client and server enforced):**
  - Allow **bounded search/list**: fetch entity IDs or lean summaries for a
    search query.
  - Allow **deep single-entity read**: fetch rich data for **one** entity.
  - Allow **bounded batch-by-ID** (explicit max IDs per call) specifically to
    prevent **N+1 follow-up loops** after a search.
  - **Reject "get ALL data for ALL entities."** Clients must not request
    unbounded dumps, and servers must not expose endpoints that enable them.
- **Hard pagination & ingress bounds.** Enforce mandatory pagination with a
  safe default and a hard server-side max page size (prefer cursor/keyset
  pagination over deep `OFFSET` on large datasets). Cap batch counts, field
  expansions, and query depth; pair with ingress body/header limits in
  [envoy-and-edge](../envoy-and-edge/SKILL.md).

## Retry-Safe, Machine-Readable Error Taxonomy

- **Map failures accurately to transport semantics.** Return `4xx` /
  `INVALID_ARGUMENT` / `NOT_FOUND` / `FAILED_PRECONDITION` for non-retryable
  caller errors, and `429` / `503` / `UNAVAILABLE` for retryable transient or
  overload failures so [client-resilience](../client-resilience/SKILL.md)
  retries behave safely.
- **Avoid misleading status codes.** Never wrap errors inside `200 OK`, and do
  not surface client validation errors as `500` (triggers retry storms and
  false SLO alerts).
- **Emit structured codes.** Return a stable machine-readable error code, a
  safe human message, and the UUIDv7 correlation ID
  ([telemetry-and-tracing](../telemetry-and-tracing/SKILL.md)) so clients
  branch on codes rather than fragile message text.

## Versioning, Tolerant Readers & Schema Evolution

- **Tolerant readers (clients).** Ignore unknown response fields by default
  and handle unknown enum values gracefully (explicit fallback branch) so
  server rollouts do not break deployed clients.
- **Clear upgrade & deprecation paths (servers).** Prefer additive evolution
  within a version (optional fields, new enum variants); bump major versions
  (`/v2`, new proto package/method) only when breaking changes are unavoidable.
  Signal retirements with explicit metadata (`Deprecation`/`Sunset` headers,
  changelogs) and an explicit `N`/`N-1` overlap window. Never silently change
  the meaning of an existing field or error code.
- **Expand-and-contract.** Stage breaking API or database schema changes
  (renames, drops, type changes) across separate releases—**expand →
  migrate/dual-read → contract**—so rolling deploys, canaries, and rollbacks
  ([service-runtime](../service-runtime/SKILL.md)) stay safe at every step.

## Data Ownership & Durable Event Publication

- **Private datastore ownership.** Each service owns its private tables/schema;
  other services integrate via its API or published events rather than reading
  or writing its internal tables directly (shared DB coupling breaks evolution,
  bypasses authZ/caching/bounds, and hides abusive queries). If extreme
  performance requires shared read access, formalize a versioned read
  projection/contract.
- **No silent dual writes.** Avoid "commit to DB, then fire-and-forget publish
  to broker/webhook" where a crash between the two permanently diverges state
  (see the half-committed state floor in
  [resilience-and-recovery](../resilience-and-recovery/SKILL.md)). Persist
  outbound events in the same DB transaction (**transactional outbox**) or
  stream via CDC, paired with idempotent at-least-once consumers
  ([service-runtime](../service-runtime/SKILL.md)).
