# Beads Writer Workflow

## Understand and Reuse

Inspect the target repository's instructions and the affected source. Take
scope, priority, and authority from the owner and applicable governing contract; ask only for
material information those sources cannot supply. Search open and recently
closed beads, active PRs, and concrete symbols/files before creating work.
Attach provenance to existing outcomes instead of duplicating symptom beads.

Apply the shared
[`work-allocation contract`](../../../../th-projects/references/work-allocation.md)
for proportional governing contracts, accepted outcomes, cohesion, semantic
readiness, and current packet shape. Use its Governing Contract section to
decide whether existing evidence suffices or a formal spec/approval is required.
The execution representation is defined by the
[`delivery model`](../../../references/delivery-model.md).

## Choose Tracking and Delivery Boundaries

| Situation | Action |
|---|---|
| One cohesive outcome with no existing tracking | Write one bead. |
| Several related corrections already have beads | Retain their criteria and propose one delivery package under an existing anchor. |
| Several beads filed for one run or epic | Plan their packages now with `package:<name>` labels (below). |
| Small independent fixes (deflakes, doc or lint repairs) | One batch package: one PR, one commit each. Never mix in production-behaviour changes. |
| Independent outcomes or different hard gates/rollback paths | Keep separate packages and clear ownership. |
| Shared prerequisite used by competing features | Link one canonical prerequisite and owner; do not clone implementation scope. |
| A foundation or dark slice can land before activation | Track the slice truthfully and retain the larger accepted outcome as partial. |

A file, layer, scenario, or review specialty is not automatically a boundary.
Compare module/interface, fixtures, migration/config, and review surface for
cohesion. Split when doing so reduces actual implementation/review risk or
provides independent safe landing, not to hit a child-count quota. There is
no required milestone hierarchy. Existing related beads can share a delivery
cycle without being rewritten or replaced by a new umbrella bead.

### Plan packages when filing several beads

A sprint delivers a labelled package as one unit, so grouping at authoring
time is what saves the per-PR cost. The
[planned-package rule](../../../references/delivery-model.md#planned-packages)
owns membership, anchor choice and the member cap; group by it, not by tree
position:

- same files, contract, fixture or migration, and one rollback path;
- same gate status: a member waiting on an owner act shares a package with
  ungated members only when that gate is a filed bead the member depends on,
  so the ranker can hold exactly the dependent part;
- a serial chain one owner would work in order;
- at most the cap, and a size one reviewer can read
  ([what a PR costs](../../../references/delivery-model.md#what-a-pr-costs)).

```bash
bd update <id> --add-label package:<name>                      # every member
bd update <anchor> --metadata '{"delivery_plan":{"anchor":true}}'  # only to override the default anchor
bd update <id> --append-notes "[<date> planner] Planned delivery package <name> (label package:<name>): members <ids>; anchor <id or default>. Each member keeps its own acceptance."
```

Leave a bead unlabelled when it is a full reviewable story alone.

Use dependencies for real prerequisites. Record preferred package order and
context locality as guidance; do not manufacture blockers solely to steer a
queue. For cross-cutting persisted contracts, consider representation →
propagation → enforcement when each state is safe to land and roll back.

## Write the Current Packet

Use [`fields-and-examples.md`](fields-and-examples.md) for field selection.
Keep one operative packet with the current outcome, exclusions, source surface,
relevant failure behavior, documentation impact, named seam checks, actual
prerequisites, and exact governing references. Fill `acceptance_criteria` with
observable member acceptance; a description-only checklist is insufficient.

Cold-start self-containment means a fresh owner can resolve the current
instructions and authority. Link the governing request or behavior evidence,
applicable spec sections, and relevant immutable historical artifacts. Do not inline the archive, repeat full contracts in every member,
or preserve superseded alternatives as competing current instructions.

For work that changes product or architectural contracts, distinguish approved
direction from adopted behavior and executable scope. For a newly changing shared
architectural contract, record the settled interface and a
focused source feasibility check once before releasing its dependents. Stable
existing contracts need no new review ritual. `packet-complete` describes
unambiguous current scope; `runnable-now` also requires real dependencies,
ownership, and sign-off to permit execution. Mechanical lint alone proves
neither semantic readiness nor authority.

## Preserve the Accepted Outcome

Keep the original outcome and mandatory acceptance visible until completion or
an authorized scope amendment. Foundation merges and dark implementations can
close their own member acceptance; they do not prove user-facing activation or
runtime acceptance. Record remaining criteria on the same outcome rather than
creating a new residual programme after each slice.

When cross-child/end-to-end proof is needed, use one finite closeout path under
[`reconciliation-beads.md`](reconciliation-beads.md). An outcome checklist or
existing report may serve; do not add a new bead when the existing path suffices.
Routine correctness repairs stay with the active owner/package/PR. Route only
actual new scope or governing-boundary changes out through their real gate.

## Create and Verify

Use `bd` in the target repository. Preserve existing foreign claims. Create
parents and genuinely new prerequisites first, capture returned IDs, then
wire dependencies explicitly with `bd dep add`. Use `bd create` with real
descriptions instead of title-only quick capture for executable work.

Read back the created or amended records, check graph acyclicity and actual
ready state, and run `bd lint` where supported. Verify accepted requirement
coverage, no duplicate ownership, and current packet references against the
source. Tracker failure stops writes; diagnose it through known-error guidance
without destructive tracker repair. Follow the target repository's own Beads
persistence/session-close process.

Report IDs, titles, priorities, proposed package boundaries, real waits, and
the next completion proof. Authoring hands allocation to an outcome owner
(a sprint); it does not launch execution.
