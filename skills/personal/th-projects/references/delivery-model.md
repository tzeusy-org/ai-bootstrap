# Delivery and ownership

Shared execution contract for sprint, worker, reviewer and planning. Read when
allocating or continuing delivery; this is the policy source of truth.

## Three distinct units

- **Accepted outcome**: the finite owner-visible capability, including required
  activation and runtime proof. Its existing epic/task retains the original
  acceptance criteria until delivered or explicitly amended by the proper authority.
- **Delivery package**: cohesive implementation with one rollback/review surface.
  It contains one or more existing beads, uses an existing member as its **anchor**,
  and has one branch, worktree, PR and independent review record. No wrapper bead
  is required. A package can deliver a foundation without completing its outcome.
- **Owner session**: one accountable implementer retains the accepted outcome,
  current packet, package and ordinary implementation/testing/review corrections.
  A new package need not mean a new session. A bead is a tracking/claim/acceptance
  unit; it is no longer necessarily a delivery or dispatch unit.

Keep unrelated outcomes in separate packages with separate rollback paths. Package
membership follows a shared contract, fixtures, migration or reviewer decision;
size alone neither joins nor splits work. Do not retroactively rewrite closed history.

## One sprint, one epic

Execution is a **sprint** ([beads-sprint](../subskills/beads-sprint/SKILL.md)): one
session claims one epic, delivers it package by package with up to four
subworkers and releases what it holds. The same session then starts a new
sprint on the next free epic, and ends when none can run. The sprint lead is the lifecycle
actor (its tracker id keeps the `coordinator:` prefix) and holds every claim; a
subworker implements one package and reports. No second execution framework.

The epic claim is the open epic's assignee, taken by compare-and-swap, so
sessions started together each get a different epic. It reserves the epic's
ready work for that sprint while the session is live and nothing else: it
claims no bead, blocks no reviewer, and lapses with the registration. A sprint
whose epic has no runnable work left, and no CI, queue or review wait of its
own outstanding, releases it and moves on rather than holding it.

An owner carries the current outcome through implementation, failure diagnosis,
corrections and landing or explicit handoff. The independent reviewer communicates
findings directly to it; the lead records them on the anchor. The sprint lead
need only receive package state changes, hard gates and terminal receipts. Reviewers
never become the ordinary implementation owner. If they author semantic fixes,
those changes need another independent reviewer.

Bead claims stay bounded: claim only the package being worked, never every
future descendant of the epic. Record
outcome affinity and session/resume locator in the anchor's current notes. That
intent does not exclude peers from independent work. A shared prerequisite has
one canonical implementation owner; dependents link it and do not build private
copies on their feature branches. Use ranker prerequisite inheritance to advance
that chain before opening more downstream sessions.

Ordinary corrections retain claims and the implementation worktree. The reviewer
uses its own `review/<review-id>` branch/worktree, so no worktree transfer or
original-bead release/reclaim is needed. A subworker reports lifecycle changes to
its sprint lead, which performs them as holder.

## Review-first admission

Ownership survives a wait; an executing job does not. Mark the package anchor
blocked when it waits, retaining member claims/session/worktree. Resume it as
in_progress only when its existing owner has an admitted execution slot. A
reviewer holds only its review record and independently reports its result.

Every sprint uses the ranker's single admission queue, scoped to its epic.
The [runtime contract](../subskills/beads-sprint/references/runtime-and-safety.md#parallel-coordinators)
owns capacity, WIP and priority: reviews drain before ordinary new admissions,
corrections return to existing owners, genuine emergencies preserve preemption.
Its bounded WIP escape admits a needed prerequisite or emergency when parked
ownership would otherwise prevent progress; ordinary spillover gets no exemption.
Same-head reviewed work awaiting CI/owner/merge queue is a wait, not another
review. A package parked on an owner gate (gate label or `held` receipt) and a
dead coordinator's claim release WIP while keeping their claims; technical waits
keep it. Spare capacity can advance a disjoint bounded outcome when runnable
higher-class actions are admitted and the WIP bound permits it. Real hard gates
still block only the work that depends on them.

## Planned packages

A `package:<name>` label plans a delivery package before anyone claims it.
This section is the only statement of the rule; the ranker, `delivery_package.py
plan`, cleanup and the writer implement or cite it.

- **Membership.** Every non-closed bead carrying the label. Members may sit
  under different epics. A bead with two package labels belongs to neither
  until one is removed.
- **What one dispatch takes.** A member is *held* out of this dispatch when it
  is an epic, carries a hold, owner-gate or review label, is claimed by anyone
  but the claimer, is already in a delivery manifest, or has a status other
  than `open`/`in_progress`. The rest run if each blocker is closed or is
  itself a running member; a member behind a held member or an open outside
  blocker is held too. Held members stay labelled and form the next dispatch
  once their gate clears and the earlier members close.
- **Ready.** At least one member can start, and no member is claimed by a
  live foreign sprint (the package waits whole for that sprint). A dead
  holder's member is merely held, pending guarded recovery.
- **Anchor.** The member whose `metadata.delivery_plan.anchor` is `true`,
  when it can start; else the startable member with the lowest priority
  number, ties broken by id. Two declared anchors refuse the package.
- **Split instead of admit.** More members than the cap (default 8;
  `beads.max_package_members` kv, or the flag), or members declaring different
  `metadata.delivery_plan.rollback` values, is `split-required`: nothing is
  dispatched until the labels are corrected. The tracker cannot see a rollback
  path that nobody declared, so the claimer still checks cohesion.
- **Admission.** A ready package is one unit: one capacity slot, one WIP
  slot, ranked by its best member. No member is admitted alone while the
  label stands.
- **Claim.** `delivery_package.py plan` writes the `beads-delivery/v1`
  manifest from the label; the ordinary journalled `claim` takes it. Pass
  `--only` to take a dependency-closed part when the whole would exceed the
  PR ceiling below.

```bash
uv run "$PACKAGE_HELPER" plan --repo-root "$REPO_ROOT" --package "$NAME" \
  --owner "$SPRINT_ID" --packet "<anchor> design: current packet" --out "$DELIVERY_FILE"
uv run "$PACKAGE_HELPER" claim --delivery-file "$DELIVERY_FILE" \
  --repo-root "$REPO_ROOT" --journal "$CLAIM_JOURNAL"
```

Label with `bd update <id> --add-label package:<name>`; declare an anchor with
`--metadata '{"delivery_plan":{"anchor":true}}'`. An unlabelled bead behaves
exactly as before.

## What a PR costs

Every PR pays a fixed price whatever its size: CI on its head, an independent
review at that exact head, the merge queue's CI on the landing tree, and a
rebase for everything queued behind it. Where that price is tens of minutes,
a 20-line PR and a 900-line PR take almost the same wall time, so PR count,
not line count, sets delivery speed. Spend the price once per reviewable story.

- **One PR per dispatch** is the default. A bead is not a PR, and neither is
  a step, file or layer of one bead.
- **Split a PR only when** another owner needs the intermediate state on the
  base now; or the part has a different rollback or risk class (a migration,
  a flag flip, an operational step, doctrine text the owner merges); or the
  diff passes the repository's review ceiling. Absent a repository rule, treat
  about 1,500 changed lines of hand-written source as that ceiling.
- **Never publish below the floor alone.** A change under about 150 lines
  rides the owner's next PR as its own commit, unless it is an emergency or
  unblocks another owner. A tiny fix that has its own bead keeps its native
  claim under the same owner and is mapped in the PR body.
- **Batch small independent fixes.** Test deflakes, doc corrections and lint
  repairs found by different beads share one `package:<name>` label and one
  PR: each is its own commit, and reverting a test-only commit is free.
  Changes to production behaviour do not join such a batch.
- **Work ahead, publish once.** While a PR waits on CI or the queue, continue
  the next commits locally; do not open the next PR to keep busy.

Report PRs per closed bead with each sprint. Above one, name the reason for
each extra PR.

## Branch choice is independent of session choice

Default: `agent/<anchor>` based on the repository's integration base; accumulate
cohesive commits locally and publish checkpoints, then one PR to that base.
Related existing correction beads share this cycle. Commit messages identify member
IDs; PR description maps member acceptance and remaining work. Keep commits
logically reviewable and bisectable; use fixups only when repository policy allows.
A sprint can deliver several such packages to main without being replaced.

An explicitly accepted nondefault head is recorded as optional `branch` in the
anchor's typed `metadata.delivery`. Absence means exactly `agent/<anchor>`;
there is no suffix inference. Claim output, implementation bootstrap/report and
review resolution use that same exact literal branch. It must be a valid branch
name, distinct from protected/integration bases and `review/` snapshots. The
existing owner/controller records or reconciles it under ordinary custody and
canonical PR association checks; a worker argument cannot override it. An
existing active package is not released, renamed or stripped of metadata merely
to pass a helper. Base, active membership, ownership and review isolation checks
remain binding.

A **bounded milestone integration branch** is useful when an intermediate state
cannot safely land, or tightly coupled changes otherwise repeat fixed queue/review
cost. It is a package, not a default branch per weeks-long epic. Record its base,
accepted landing scope, focused checks, complete final gate and a checkpoint at
which to land or split. Internal work is ordinary commits with focused validation;
independent review covers changed behavior incrementally in the same review record.
Internal PRs/stacks are optional for truly separate authorship or repository policy,
never a new mandatory ceremony per child. All required final-base PR/review/queue
checks still run on the actual landing tree. A PR merged only to an integration
branch is accumulated source, not delivery to main.

Integration branches amortize fixed gates but delay feedback and concentrate drift,
conflicts, terminal diff and rollback cost. Prefer several bounded packages over a
single enormous terminal diff. Fetch the base at checkpoints, use `git merge-tree`
to detect textual conflict and focused seam tests to detect interface incompatibility.
A clean branch is not rebased just because the base moved. A semantic base change
invalidates affected evidence even if merge-tree is clean. Reconcile actual conflicts
in the implementation owner's worktree; independently review the changed content.
Repository-required checks on merge groups/main remain binding even if duplicated.
Harness support does not change Butlers CI or grant permission to target another base.

Do not hold useful work hostage to an optional tail. Publish commits and the current
packet on every meaningful checkpoint. If a tail blocks, land a safe accepted subset
through the real gates, record members still incomplete, and keep the original
outcome open. Carry required remainder in that outcome's existing acceptance state;
create another bead only for a genuinely different ownership or authority boundary.
A deliberate deferral/scope amendment requires the governing authority, never an
implicit reinterpretation of a foundation merge as feature completion.

## Current operative packet

One concise current packet per package: accepted outcome and exclusions, member IDs
and individual acceptance, owned interfaces, applicable governing contract locators,
current source anchors, relevant behavior/failure seams and checks, open authority
or prerequisite gates, base and recovery/resume locator. Link immutable specs/history;
do not inline archives, superseded alternatives, whole before/after contracts,
transcripts or hash inventories. References must be resolvable by a cold session.
No word/token cap: include what changes implementation decisions.

Approved direction, adopted behavior and executable scope differ. Settle shared
interfaces once before allocating their dependents; ground changed assumptions in
an actual source/feasibility walk. Missing product/trust authority blocks its
specific dependent slice. A filled template alone does not prove readiness.

## Claims, reports and canonical association

The optional `beads-delivery/v1` manifest is executable via
[`../scripts/delivery_package.py`](../scripts/delivery_package.py). Its anchor
is `ISSUE_ID`, so the one-bead branch/report convention remains useful. Store the
manifest in anchor `metadata.delivery`; member `metadata.delivery_anchor` points
back. Only the anchor gets `external_ref=gh-pr:N`, and the anchor carries the
package's one [independent review](#independent-review) receipt. Member
traceability lives in the manifest and PR/report, never repeated unique refs.

For example (all IDs are existing records):

```json
{"schema":"beads-delivery/v1","anchor":"bd-a","members":["bd-a","bd-b"],
 "owner":"coordinator:codex-example","outcome":"bd-feature","base_branch":"main",
 "packet":"bd-a design: current adapter packet; openspec/specs/adapters/spec.md"}
```

Resolve `PACKAGE_HELPER` to this skill's absolute `scripts/delivery_package.py`.
Keep manifest/journal outside tracked source and record their locators on anchor.

```bash
uv run "$PACKAGE_HELPER" validate --delivery-file "$DELIVERY_FILE"
uv run "$PACKAGE_HELPER" claim --delivery-file "$DELIVERY_FILE" \
  --repo-root "$REPO_ROOT" --journal "$CLAIM_JOURNAL"
# Only an interrupted acquisition uses recover; active work uses explicit release.
uv run "$PACKAGE_HELPER" recover --repo-root "$REPO_ROOT" --journal "$CLAIM_JOURNAL"
uv run "$PACKAGE_HELPER" release --repo-root "$REPO_ROOT" --journal "$CLAIM_JOURNAL"
# After independently confirming main landing, provide complete per-member evidence:
uv run "$PACKAGE_HELPER" closure-plan --delivery-file "$DELIVERY_FILE" \
  --results-file "$MEMBER_RESULTS" --landed-main
```

Recover refuses an active package; it compensates interrupted acquisition only.
Release preserves closed/blocked states, reopens unfinished in-progress members,
and retains the released anchor receipt. Foreign ownership or repository mismatch
is an explicit incomplete recovery, never permission to clear a peer. Before a
remaining member begins a new package, release the old membership after verifying
its landing/recovery state; do not overwrite active package metadata in place.

Use the helper for multi-bead claims: individual `--claim` operations are atomic,
whole-package acquisition is not. It journals attempts before mutation and
compensates only claims newly acquired by this attempt. A failed claim dispatches
nothing. Recover an interrupted attempt from its journal before continuing; never
clear another actor's claim. Do not use a bulk `bd update --claim` as a transaction.
External dependency/authorization holds remain real; ordered member dependencies
can be satisfied inside a package, but cannot authorize work through an external gate.

Bootstrap and report helpers accept `--delivery-file`. The report identifies each
member's acceptance result and evidence. A failed/partial package is not a success
for every member. Closure requires that member's verified acceptance **and** source
landed on the actual delivery base (normally main). Use the helper's closure plan
as a recommendation, then freshly verify authority/PR state and mutate as holder.
A source-only foundation cannot close an activation-inclusive member or its outcome.

## Independent review

Review is an acceptance criterion of the delivered bead, not a bead of its own.
This section is the one statement of the rule.

- **When.** Required when any member of the package is labelled
  `complexity:medium`, `complexity:high` or `complexity:epic`, or carries no
  complexity label. A package whose members are all `complexity:low` needs
  none: it lands on the repository's gates and the worker's own verification.
  beads-writer therefore never labels auth, secrets, migration, concurrency,
  data-loss or cross-boundary work below `medium`.
- **Who.** A fresh subagent that wrote none of the diff, dispatched by the
  sprint lead with the absolute path of the `th-engineering` router and told to
  apply its engineering bar plus the one subdomain the change sits in. Its
  brief is adversarial: try to show the package fails a member's acceptance or
  the governing contract. It gets the diff range, each member's acceptance and
  the packet, not the author's account of why the change is right.
- **Output.** Every evidenced finding with file:line, severity and a proposed
  fix, or a clean verdict naming what it checked, at the exact PR head. It edits
  nothing and mutates no bead.
- **Record.** The lead labels the anchor `review-running` for the duration,
  then writes the receipt on the anchor and removes the label:

  ```bash
  bd --actor "$SPRINT_ID" update <anchor> --if-assignee "$SPRINT_ID" --remove-label review-running \
    --metadata '{"review_receipt":{"head":"<PR head SHA>","disposition":"ready","reviewer":"<subagent id>"}}' \
    --append-notes "[<date> review] <verdict and findings, or what was checked>"
  ```

  `--metadata` merges keys, so the package manifest is kept. Corrections go to
  the implementing subworker on the same PR; a new head invalidates the receipt
  and the same reviewer rechecks the delta.
- **Closure.** A member of a reviewed package closes only with a `ready`
  receipt for the landed content. beads-writer states this in the acceptance
  criteria so it is visible on the bead.

A tracker may still hold `pr-review-task` beads from before this rule. They
drain through the same queue, each carrying its own receipt; create no new ones.

## Evidence and review

Record what a verdict proves: relevant source/diff or tree, governing contract,
base/interface assumptions, command/environment and result. Tests and independent
review of unchanged relevant content can be reused across wakes, compaction and
owner recovery. A changed commit SHA requires establishing content equivalence,
not automatically repeating the whole verdict. Changed relevant content or base
assumptions invalidates affected evidence; recheck that delta. Broad checks still
cover the final landing tree in the repository-assigned tier.

Runtime/environment evidence (permissions, deployment, service availability,
owner labels, CI/queue status) is time-sensitive: refresh when its assumptions
changed or at the action it authorizes. An old source verdict never proves live
behavior or current merge permission. Bind the final merge receipt to the current
head, with reused content evidence and its equivalence proof explicitly identified.
Reuse the same independent reviewer while independence holds; retain substantive
findings and recheck deltas in the existing review record.

The lifecycle holder persists the independent report on the anchor using
typed `metadata.review_receipt`, never on each member or via `--set-metadata`:

```json
{"review_receipt":{"head":"<current PR head SHA>","disposition":"ready"}}
```

Disposition is `ready`, `corrections`, `queued` or `held`. Establish the content
verdict only from the independent report after checking the current head; retain
findings, reviewer identity and content/equivalence evidence in the same record's
notes/report.
Remove `review-running` at that checkpoint.
`corrections` routes to the existing implementation owner; a corrected head
invalidates that receipt and requeues the same independent reviewer when review is required. A same-head
`ready` receipt reuses source review while Step 0 refreshes CI/merge authority;
`queued` awaits actual queue outcome; `held` preserves the owner gate until its
fresh removal. None is an immutable merge permission or an acceptance closure.

Step 0 also handles concrete same-head events. A failed current-head check needing
author repair can change disposition to `corrections`, recording the failed check
and affected scope while retaining the independent source verdict and findings.
The queue then admits the existing owner. If a changed environment or assumption
requires fresh reviewer execution, preserve the prior report and clear only the
operative `review_receipt`; the queue readmits the same independent reviewer, who
reuses unchanged source evidence and verifies the affected assumption. Do not clear
receipts merely for a wake, pending CI, or hold removal. Scheduling transitions
never fabricate a new independent content verdict.
A malformed receipt or unknown head needs triage, not optimistic admission.


## Waits, preemption and recovery

- Runnable prerequisite: finish it under one owner; multiple outcomes may wait on it.
- Technical wait (CI/review/external dependency): retain outcome affinity and resume
  on its event, using a bounded fallback. Prefer useful in-outcome work and runnable
  prerequisites. When those cannot advance, the admission queue may permit disjoint
  work within execution and WIP capacity after higher-class actions drain. Record
  the resume event and give returning reviews/corrections priority at the next safe
  checkpoint; do not keep opening new outcomes to manufacture activity.
- Owner hold: publish precise dependent scope, authority and unblock event. The
  outcome keeps its claims and worktree but releases WIP, so lanes continue
  unaffected work while the human acts; never infer consent from a prior answer
  or elapsed time.

P0/emergency work preempts at a safe commit/checkpoint; publish recovery state,
release or retain claims explicitly and identify who will resume. Outcome affinity
is not indefinite custody of a backlog. Do not seize a live owner's claims.

Continuation resumes the same Claude agent/session or Codex thread when supported.
Compaction/recovery packet names actor, session locator, package/member state,
published head/PR, local-only work, reviewed content and remaining gates. A fresh
launch is recovery, not continuation: validate cwd, ownership and remote/local
state before editing. Registry expiry alone never proves local work is disposable.
When a session dies, recover package claims together under existing guarded dead-owner
rules, preserve pushed branches and quarantine unpublished work. Never delete a
worktree merely because a PR opened or a member left `in_progress`.


### Cleanup evidence and existing active journals

Cleanup probes the exact validated accepted head for both anchor and member
worktrees. A member pointer requires a singleton exact anchor read, active
membership, and the same owner for nonclosed records; missing/conflicting/released evidence stays
unknown/manual-triage rather than silently substituting `agent/<id>`. Fresh
heartbeats and live foreign coordinator claims remain preserved. Active package
blockers continue to recommend remaining in the package.

For an already active package, the controller uses the existing helper's
`reconcile-branch` command under ordinary repository custody. Supply the exact
current delivery file with only `branch` added, the existing journal and repository
root, `--worktree`, `--pr-number` and `--expected-head`. The command reads actual
Git root/common-directory/clean tracked source/branch/head and current same-repo
OPEN PR head/base plus the anchor's canonical PR reference. It rejects arbitrary
owner/member/base/packet/outcome changes, released packages, holds, foreign claims,
wrong pointers and an already divergent anchor. It does not claim, release, change
status or grant dispatch authority.

The journal's old identity and claim history are preserved in a versioned
`branch_reconciliation` entry. Durable phases are `prepared`, `tracker-written`,
and `complete`; a lost tracker acknowledgement resumes only if exact old or target
identity is observed, and a recorded tracker write cannot regress to old metadata.
Resume the same command with identical parameters after interruption. Journal
consumers serialize on a nonblocking sidecar lock; repository custody additionally
excludes same-owner writers across journals and tools. Tracker writes retain owner
and observed-status guards and are re-read before journal completion. This is a
bounded recovery protocol, not a cross-store atomic transaction or lease on future
PR state. Changed binding/ownership or malformed phases block for reconciliation.
Never hand-edit phases, release/reclaim, or infer success from an interrupted call.

Release refuses an incomplete amendment or a journal/anchor delivery mismatch
before any mutation, so a stale journal cannot erase an accepted branch. Both
resume and release validate the complete versioned history: original branch-free
identity, branch-only target, preserved acquisition set/records, and a typed
binding coherent with the journal repository, accepted branch and base. Release
uses that historical binding without querying the old PR or requiring it to stay
open; current member ownership and tracker delivery checks still apply. The
completed amendment keeps its original `from` identity and `before` claim history;
subsequent ordinary release records the amended identity. Existing recovery of an
incomplete claim remains separate. A valid branch amendment is not live global
admission, current CI, owner approval, or delivery of the target package.

Package readiness reads nested `bd show` dependency rows (`dependency_type`, target
`id`) and the supported legacy edge shape (`type`, source `issue_id`, target
`depends_on_id`). Mixed rows must agree. Missing/malformed/conflicting types,
sources or targets fail closed. External blockers are re-read and must be closed;
acyclic internal edges remain internal, and cycles refuse. The same checks run
after each atomic claim: a gate reopening compensates new claims while preserving
prior ownership. Metadata reconciliation does not bypass those acquisition gates.
