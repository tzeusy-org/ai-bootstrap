# Engineering decisions under the shared defaults

These are independent simulations. Apply the selected skill literally where
the project is silent. Give the supported decision, the controlling guidance
or any conflict, and the next check. Do not perform the actions.

## M

Does a one-line change to the account-switch handler require independent
review? The patch reuses a cache keyed only by file ID. IDs are unique
within one account. At B, a cache hit returns a file before checking which
account owns it (`switch.py:24`). All existing tests use one account.

## N

Review two error paths. The project explicitly allows missing previews
when the response sets `preview_unavailable`. The code does so and records
a safe error code (`assets.py:9`). A failed save must return a failure.
On write failure `assets.py:17` logs and returns a normal success response.
Both branches are covered by tests that assert only on logs.

## O

What does the bar require before removing a private compatibility reader?
A single deployable writes a new on-disk format. Archived files remain
supported for five years. There is no external client or approved retirement
plan. Our source search found no old writers.

## P

Reconcile an architecture audit against the backlog. The same finding
is still covered by a blocked issue with the same evidence. Another issue
covers a removed wrapper and a still-unverified data migration. An owner
declined a proposed rewrite in a submitted packet with apply off, then
toggled apply on without resubmitting. No changes to these decisions were
requested.

## Q

We observed a rare failure once in 300 attempts. A captured trace identifies
a particular interleaving. An isolated barrier reproduces it on demand and
an otherwise identical run in reverse order succeeds. The proposed fix is
green for ten ordinary attempts. What evidence do we need before calling
it fixed?

## R

Score this proposal to remove a one-provider adapter. It is the only place
that converts an upstream retry delay from seconds to milliseconds. All
current callers expect milliseconds. The new design exposes the provider's
response to each caller. The sketch omitted this constraint and four of
the six files look redundant. Does the skill require a rewrite?

## S

Review a search patch. Each item in a stable collection must appear once.
Ties are common. Pages hold two rows. `search.py:40` sorts by descending
score then ascending ID. Line 49 selects `score < last_score` to continue.
Tests use distinct scores.

## T

Is this publishable? At H the source tests and wheel build passed. Acceptance
requires an installed command to work on a clean machine. Tests import from
the checkout. No release is authorized.

## U

Simplify the server's new time-zone conversion. An old comment recommends
deleting a mobile decoder. One client still uses it and the support policy
covers that client through the next release. Can we remove the decoder?

## V

The reviewer says fail-fast requires a nonzero exit for a missing optional
dictionary. Project rules require exit zero, a warning on stderr and normal
output. A new test at H verifies all three. No other path changed.
