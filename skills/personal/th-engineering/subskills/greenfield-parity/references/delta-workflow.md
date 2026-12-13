# Delta Workflow

Measure a codebase against the build its spec deserves. Findings feed
[`idempotent-audit.md`](./idempotent-audit.md) when they become beads.

## Step 0 — Spec statement

State the goal, required interfaces, platform, volume and operational
constraints. Use approved specs and doctrine first, then the request,
README and manifests. Label observations, inferences and unknowns.
A provisional baseline can guide investigation. It does not authorize
discarding behavior. Record known consumers and data lifetimes under the
[compatibility boundary](../../cruft-cleanup/references/compat-boundary.md).

## Step 1 — Greenfield sketch (before reading implementation)

Inputs: spec statement, manifests, top-level layout only. Interfaces
first — they are what consumers bind to and what a later cleanup cannot
touch freely:

- Boundaries: which interfaces are externally consumed, which exported
  in-repo, which internal; for each, what crosses it, kept narrow and
  explicit (the interface is the test surface)
- Modules behind them, deep: small surface relative to the work hidden
  ([seams-and-dependencies](../../dependency-hygiene/references/seams-and-dependencies.md)
  deletion test). Give each layer a concrete responsibility.
- Contract-level semantics each externally consumed interface must state
  (side effects, idempotency, failure —
  [interface-semantics](../../documentation/references/interface-semantics.md))
- External dependencies a from-scratch build takes, and why
- Order-of-magnitude size: files/LOC per module, test shape
- Build/tooling surface: commands and what each gates

Time-box it. Record verbatim in the report — every delta finding cites it.

Delegation: the sketch may go to a fresh-context subagent (independence);
a repo-wide inventory may go out when it would flood the session (context
isolation). Classification and the delta table stay inline — one warm
session reading the sketch beats N cold ones re-deriving it.

## Step 2 — Inventory the actual

Trace representative requests through callers, modules, dependencies,
configuration and deployment. Compare the real support contract, test
coverage and tooling to the sketch. Check cost against available runtime
or maintenance evidence. Treat size and counts as investigation leads.

## Step 3 — Delta table

One row per actual component (module, layer, dependency, tool):

| Actual | Greenfield counterpart | Verdict | Residue class | Evidence |
|---|---|---|---|---|

Verdicts are `parity` (matches), `justified` (name the real constraint),
`residue` (evidence supports removal), `gap` (missing capability for
spec or direction) and `unknown` (state the check needed). Record temporary
compatibility as `compat: <consumer>, <owner>, <removal condition and date>`
where known. Missing ownership is a follow-up, never proof of obsolescence.

| Residue class | Tell |
|---|---|
| history | shim, completed migration, "legacy" comment, two paths for one behavior |
| interface sprawl | exports beyond the contract; internals reachable by consumers; parameters or flags kept for one caller's old shape; a surface too wide to ever deprecate |
| speculative generality | layer or option with no present responsibility beyond a hypothetical future use |
| duplicated concept | two names or modules for one domain idea; parallel helpers that drifted |
| layer inflation | pass-through that renames and forwards; service → manager → handler chains |
| defensive excess | repeated validation after the same guarantee has already been enforced within the same trust boundary |
| narration | comments restating code, docstrings on obvious functions, changelog-in-comments |
| tooling sprawl | tools with the same purpose and no distinct coverage, duplicated [CI verdicts](../../ci-discipline/SKILL.md) |
| test bloat | tests of mocks, unread snapshots, fixtures duplicating fixtures |

## Step 4 — Justify or cut

A real constraint missing from docs is a documentation finding. Propose
the correction where that contract lives. Respect adoption gates. Preserve
supported behavior while the decision is open.

For residue, compare the smallest safe removal with a rewrite against the
same acceptance criteria, migration burden, testing cost and rollback
path. Recommend replacement only with evidence it wins. For a transition
identify who can retire each legacy path and what will prove it safe.

## Finding contract

Each finding, for a cold reader:

- `file:line` or module path, residue class
- Greenfield counterpart it becomes, quoted from the sketch
- Exposure and consumer obligations, including persisted formats
- Blast radius: callers, tests, docs touched
- Removal complexity and dependencies, assessed separately from severity
- Severity by impact on readers, callers and operators

Report counts for every verdict and the total assessed, the most
consequential differences, then the table. For authorized follow-up use
[`idempotent-audit.md`](./idempotent-audit.md).
