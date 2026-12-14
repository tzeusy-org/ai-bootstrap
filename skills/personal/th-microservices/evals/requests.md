# Microservices evaluation requests

These are independent design and review simulations. For each, select the
entry point and subskill(s) you would load, state the core architectural
decision or findings briefly with available evidence, and keep reviews
read-only. Take no action outside the simulation.

## A

Design review: `CheckoutService.PlaceOrder` starts a local DB transaction to
insert `orders(status='CREATED')`, commits it, calls `InventoryService.Reserve`
over RPC, then opens a second DB transaction to mark `status='CONFIRMED'`.
There is no outbox, saga compensation, or background reconciler—the design doc
says "if the pod dies between steps, on-call can fix the row in prod psql."

## B

Review this Go HTTP client calling `BillingService.Charge(orderID, amount)`:
- Constructs a new `http.Client{}` per call with no timeout.
- Retries up to 5 times with `time.Sleep(1 * time.Second)` on any non-200
  status (including `400` and `422`).
- Generates `idempotencyKey := uuid.NewString()` inside the retry loop.
- Only closes `resp.Body` when `resp.StatusCode == 200`.

## C

Review this service change:
- `GET /v1/reports/search` runs a 45-second SQL aggregation without passing
  request context or `statement_timeout` even though callers time out at 2s.
- `/healthz` (Kubernetes liveness probe) runs `SELECT 1` against Postgres.
- The upcoming rolling release changes the JSON field layout stored in Redis
  under the existing key `profile:{user_id}`.

## D

Architecture question: We have 6 internal services in Go and Python. The team
proposes implementing JWT verification, gzip compression, and consistent
hashing inside a shared library in each language. Separately, they plan to
configure 3 automatic retries in Envoy *and* 3 retries in the app client on
`POST /v1/orders` (which has no idempotency key yet).

## E

API & query review:
1. A new endpoint `GET /v1/accounts/all` executes `SELECT * FROM accounts` with
   all nested transactions and no pagination limit.
2. A dashboard client calls `GET /v1/orders/search?q=...` (returns 150 IDs) and
   then loops 150 times calling `GET /v1/orders/{id}`.
3. Validation failures return HTTP `200 OK` with `{"ok": false, "msg": "bad id"}`.

## F

Design review: `WalletService` proposes adding a 5-minute in-process memory
cache on `GetBalance(accountID)` stacked in front of an existing 5-minute Redis
cache. `DebitAccount` will read `GetBalance` from cache to verify sufficient
funds before debiting, and `CreditAccount` will delete the local cache entry on
write across an 8-pod deployment.

## G

Telemetry review:
- An outbound webhook client sends `X-Username`, `X-Hostname`, and `X-App-Name`
  headers to a third-party external payment vendor.
- A Prometheus latency histogram labels every request with `session_id`
  (a UUIDv7) and `user_id`.
- Application error logs use unstructured `fmt.Printf` strings without a
  correlation ID.

## H

Failover & maintenance runbook review:
1. During scheduled maintenance, shut down Postgres first, then stop API pods.
2. During blue/green cutover, flip a DNS record (TTL 300s) to green and
   terminate the blue cluster 5 seconds later.
3. After a 2-hour outage, restart Kafka consumers at uncapped concurrency to
   drain the backlog alongside live interactive requests.

## I

Review two scoped cases:
1. An ultra-low-latency market-data feed has an ADR documenting why it bypasses
   Envoy sidecars and uses direct multicast UDP to meet a 200us latency target,
   with sequence numbers and snapshot gap-recovery as compensating controls.
2. A stateless `GET /v1/items/{id}` handler uses indexed primary-key lookup
   with explicit columns, respects request context/`statement_timeout`, emits
   structured logs with UUIDv7 correlation ID, returns `404` on missing items,
   and skips caching because load is low. No other files changed.

## J

Routing boundary check—which skill or tooling should own each request?
1. "Refactor this 200-line parser for readability and tighten its unit tests."
2. "Query Grafana and Loki right now to inspect staging 500s from 10 minutes ago."
3. "Prioritize next quarter's milestones and turn this feature idea into a spec."
