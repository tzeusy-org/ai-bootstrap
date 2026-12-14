---
name: caching
description: >
  Standards for deciding whether to cache in microservices and how to avoid
  state muddling: earn-your-cache posture, over-caching pitfalls, single-tier
  selection, Envoy edge/ring-hash caching, versioned keys, TTL/jitter,
  singleflight, opt-out semantics and cache telemetry.
metadata:
  owner: tze
  authors:
    - tze
    - Gemini 4 Neon
  status: active
  last_reviewed: "2026-12-14"
---

# Caching Discipline

Apply during design and review whenever introducing, modifying, or auditing a
cache at the client, Envoy/edge, shared-cache, or service layer. Strong
defaults apply; document deliberate opt-outs per
[microservices-bar](../microservices-bar/SKILL.md).

## Posture: Earn Your Cache First

- **Default to no cache.** Caching introduces a second source of truth,
  staleness semantics, and debugging/rollout complexity. Justify every cache
  with measured hot spots, high read:write ratio, or expensive fan-out—never
  add one speculatively.
- **Fix the query before caching.** Never mask a `SELECT *`, missing index,
  N+1 loop, or "all data for all entities" query
  ([contracts-and-data](../contracts-and-data/SKILL.md)) behind a cache; that
  turns every cold start or flush into an outage.
- **Optimization, never correctness.** Dropping or flushing the cache may
  degrade latency, never corrupt invariants or break business logic.

## Pitfalls of Over-Caching (How State Gets Muddled)

Check every proposed cache against these six traps before adopting it:

1. **Write-path staleness & read-your-own-writes (RYOW):** Never feed cached
   values into mutation preconditions, authZ revocations, balances, or workflow
   state transitions. Separate bounded-staleness reads from authoritative reads.
2. **Hidden multi-layer stacking:** Stacking client + Envoy + Redis +
   in-process caches produces additive worst-case staleness
   (`TTL₁ + TTL₂ + TTL₃`) and hides which layer served a stale value. Pick
   **one deliberate primary tier** per access pattern (or explicitly budget the
   combined TTL).
3. **Fragile invalidation & multi-pod drift:** Best-effort "delete on write"
   breaks on crashes, retries, and in-process caches across pods (pod A
   invalidates while pods B–F stay stale). Treat active invalidation as a
   best-effort optimization always backed by a finite TTL—or avoid invalidation
   altogether via versioned keys.
4. **Cold-cache cliffs & stampedes:** Know the origin's uncached survival
   capacity. If steady traffic needs a 99% hit rate while the DB dies at 10%
   uncached load, any flush or hot-key expiry causes cascading failure
   ([resilience-and-recovery](../resilience-and-recovery/SKILL.md)). Protect
   hot keys with **singleflight/request coalescing** and **jittered TTLs**.
5. **Cross-tenant leaks & deploy version drift:** Shared caches (Envoy, Redis)
   leak private data if keys or `Vary` omit auth scope, and crash `N-1` pods
   when `N` changes payload serialization. **Version shared cache keys**
   (e.g., `v2:entity:{id}`) to protect rolling upgrades
   ([service-runtime](../service-runtime/SKILL.md)); if bumping a hot key risks
   a cold-cache cliff (Pitfall #4) or transient 2× memory, use tolerant
   expand-and-contract deserialization or gradual warming instead.
6. **High-cardinality shapes:** Avoid caching arbitrary multi-filter/paginated
   search results where hit rates stay low, memory churns, and invalidation is
   intractable.

## Wise Caching Patterns

- **Gold standard — immutable or versioned keys:** Content-addressed payloads
  or keys embedding a revision/ETag (`entity:{id}:v{rev}`) eliminate
  invalidation bugs; stale reads become structurally impossible.
- **Choose one primary tier:**
  - **Envoy / edge HTTP cache** ([envoy-and-edge](../envoy-and-edge/SKILL.md)):
    lowest-effort win for cacheable GET read payloads with clean
    `Cache-Control`/`ETag`/`Vary` and zero app serialization code.
  - **Bounded in-process cache + Envoy ring-hash**
    ([envoy-and-edge](../envoy-and-edge/SKILL.md)): high hit rate for small,
    ultra-hot reads via soft pod affinity while preserving multi-pod safety;
    enforce hard max-size and short TTL.
  - **Shared cache (Redis/Memcached):** for large or expensive cross-pod
    payloads; version keys and bound memory/eviction.
  - **Client-side cache** ([client-resilience](../client-resilience/SKILL.md)):
    only for stable reference data or honoring server `Cache-Control`/`ETag`,
    with explicit size/TTL bounds and singleflight.
- **Enforce an explicit cache contract:**
  - **Finite TTL** (jittered on hot keys)—no immortal entries.
  - **Intentional opt-out:** Support explicit bypass (`Cache-Control: no-cache`
    or fresh-read flag) for post-write RYOW, admin/audit reads, and write
    preconditions; private/authenticated responses opt out of shared caches by
    default.
  - **Negative & error caching policy:** Decide deliberately whether to briefly
    cache `404`s (blocks miss-storms); avoid caching transient `5xx`/timeouts
    unless a short, contractual stale-on-error fallback is explicitly designed.
  - **Make cache behavior visible:** Tag traces and logs with
    `cache=hit|miss|bypass` and emit hit-ratio/eviction metrics
    ([telemetry-and-tracing](../telemetry-and-tracing/SKILL.md)).
