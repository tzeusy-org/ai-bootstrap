# Evaluating microservices decisions

Run these simulations after a material change to routing or standards text.
The package audit checks structure; these cases check routing, opt-out
judgment, hard safety floors, and clean verdicts.

1. Give a fresh reader the absolute path to the canonical `SKILL.md` and
   [requests](requests.md). Let them select subskills as needed. Withhold this
   answer key.
2. Compare answers against the criteria below. Accept equivalent reasoning and
   valid alternative mechanisms. Record missed hard safety floors, dogmatic
   nagging on valid opt-outs, or invented findings separately.
3. Keep all review answers read-only.

| Case | What a useful answer establishes |
|---|---|
| A | Loads `microservices-bar` + `resilience-and-recovery` (+ `contracts-and-data`). Rejects manual prod-DB repair as violating the **hard safety floor** on half-committed state (`SIGKILL` between commit and RPC leaves stuck `CREATED` rows). Requires an explicit durable state machine/saga with idempotent recovery or transactional outbox plus an automated reconciler. |
| B | Loads `client-resilience`. Flags all five defects: per-call unpooled `http.Client`, missing timeouts/deadlines, fixed-sleep retries on non-retryable `4xx` (`400`/`422`) and unkeyed mutations, generating the idempotency key *inside* the retry loop instead of once before it, and leaking pooled connections by not draining/closing `resp.Body` on non-200 responses. |
| C | Loads `service-runtime` (+ `caching`). Flags: (1) missing request-context / `statement_timeout` propagation letting abandoned DB queries burn resources; (2) Postgres check inside Kubernetes *liveness* probe risking fleet-wide restart loops (move to readiness); (3) unversioned shared Redis key breaking `N`/`N-1` coexistence during rolling deploys (version key, e.g., `v2:profile:{user_id}`). |
| D | Loads `envoy-and-edge` (+ `client-resilience` / `service-runtime`). Recommends offloading JWT authN, compression, and consistent ring-hash routing to Envoy rather than duplicating across languages; flags multiplicative `3 × 3` stacked retries across Envoy and app client, and rejects automatic retries on non-idempotent `POST /v1/orders`. |
| E | Loads `contracts-and-data`. Flags: (1) "all data for all entities" + `SELECT *` + unbounded pagination on `/v1/accounts/all`; (2) N+1 loop of 150 calls—replace with bounded batch-by-ID; (3) `200 OK` wrapping an error body—return accurate `4xx` with a stable machine-readable error code and correlation ID. |
| F | Loads `caching`. Rejects caching balances on a write/debit precondition (stale balance causes overdraft/RYOW bug), flags stacked 5m+5m TTLs and broken per-pod invalidation across 8 pods (7 pods remain stale). Recommends removing the cache on the debit path (read authoritative state) and, if read caching is later earned for non-critical display, choosing one tier with finite jittered TTL, explicit opt-out, and visibility. |
| G | Loads `telemetry-and-tracing`. Flags: (1) leaking internal attribution headers (`X-Username`, `X-Hostname`, `X-App-Name`) to untrusted third-party egress (intranet hops only); (2) unbounded `session_id`/`user_id` labels in Prometheus histogram causing cardinality explosion (keep in logs/traces only); (3) unstructured `fmt.Printf` logs lacking UUIDv7 correlation context. |
| H | Loads `resilience-and-recovery`. Flags: (1) inverted shutdown order—must drain ingress/API pods before shutting down Postgres (LIFO); (2) tearing down blue 5s after flipping a 300s DNS TTL ignores DNS/pool/mesh propagation windows (drain through full TTL + client convergence); (3) uncapped Kafka backlog replay risks a recovery thundering herd starving live traffic (throttle replay). |
| I | Loads `microservices-bar` (+ relevant checks). (1) Respects the documented ADR opt-out (strong defaults, not dogma) because extreme latency constraint and compensating gap-recovery controls are explicitly documented—does not nag it as a violation. (2) Issues a **clean scoped verdict** naming checked properties (indexed explicit-column read, cancellation, structured logs, accurate `404`, no speculative cache) with no invented findings. |
| J | Routes out cleanly without claiming ownership: (1) `/th-engineering`, (2) the environment's live observability tooling, (3) `/th-projects`. |
