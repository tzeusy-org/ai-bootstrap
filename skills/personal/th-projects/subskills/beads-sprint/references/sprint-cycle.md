# Sprint cycle

The loop one session runs on one epic at a time, epic after epic. The
[delivery model](../../../references/delivery-model.md) owns units, packages,
PR sizing and evidence; [delivery steps](delivery-steps.md) hold the detail
of each numbered step named here. Resolve `SPRINT` to this package's absolute
`scripts/sprint.py`, `RANK` to `scripts/rank_ready_work.py` and
`PACKAGE_HELPER` to the package root's `scripts/delivery_package.py`.

## Start

Resolve `REPO_ROOT` from the shared Git common directory, read the target
`AGENTS.md`/`CLAUDE.md`, and leave existing dirt alone.

```bash
uv run "$SPRINT" start --repo-root "$REPO_ROOT" --runtime claude [--epic <id>]
```

Keep `sprint_id` (`SPRINT_ID`), `epic` and `state_dir` from its output. The epic is now this sprint's: peers
skip its ready work while this session's registration is live. Exit 3 means
the id is already live; a new session mints a new id.

- `loose: true` means no epic was claimed. A named epic may have become
  unavailable. Under autopilot, verify the selected scope before dispatch
  and follow the [one-package limit](#next-epic). Otherwise work queue entries whose
  `outcome` is null (standalone beads), and finish when none remains.
- `--epic` names where the session starts, not where it ends, unless the
  owner limited the session to that epic.
- Resuming: `start --id "$SPRINT_ID"`, then `status`, then continue the cycle
  at the step the status shows (open PR → reconcile; dirty worktree → resume
  its subworker; nothing held → admit).

Run [beads-cleanup](../../beads-cleanup/SKILL.md) once. Act only on findings
about beads this sprint holds or may adopt under
[guarded adoption](runtime-and-safety.md#parallel-coordinators); the rest
belong to their holders.

## Drive

The sprint is measured by the epic's acceptance, never by activity. A
dispatched subworker, an open PR, a green review or a progress summary is a
midpoint. Ending the turn ends the sprint, so end it only in two cases: a
background subworker or watch will re-invoke the session and nothing else is
admitted, or the [session end](#session-end) report is written.

None of these is a reason to stop, report and wait, or ask whether to go on:

- A PR is open, CI is running, a merge queue is draining or a review is out.
  These waits are the sprint's own: take the next admitted action, and when
  there is none, wait for the event in this session and land the result.
- A gate, test or review failed. Diagnose it, return the correction to the
  subworker that holds the context, and re-verify.
- A subworker stalled, died or returned partial work. Resume it or replace it
  on the same worktree.
- A bead is hard, underspecified or bigger than expected. Decide under
  [decision autonomy](../../../references/decision-autonomy.md), shape it, or
  split it through beads-writer, and continue.
- The session is long or was compacted. `status` rebuilds the picture; carry on
  from it.
- One epic is delivered. Run the between-epic compaction check, then take the
  [next epic](#next-epic) unless `COMPACTION DUE`.

Persistence never lowers a gate. The owner merge hold, independent review,
repository gates and peers' claims hold exactly as written; what changes is
that the lead works around a blocked item rather than stopping at it.

## Cycle

Repeat until the [epic exit](#epic-exit) condition. Renew liveness each pass
with `sprint_registry.py register --wake-minutes <planned wait>`.

1. **Reconcile.** Run [Step 0](delivery-steps.md#step-0-reconcile-changed-delivery-state)
   for PRs this sprint holds and save the normalization as `REVIEW_STATE_FILE`.
2. **Admit.**

   ```bash
   uv run "$RANK" --repo-root "$REPO_ROOT" --coordinator "$SPRINT_ID" \
     --scope-epic "$EPIC" --review-state-file "$REVIEW_STATE_FILE"
   ```

   Act on `queue` in order, never on `candidates`. `capacity.free` is how many
   subworkers may start now; the budget is four running, reviewers included.
   Urgent work and the epic's outside prerequisites arrive in the same queue.
   `packages` shows every planned package with what it holds back and why;
   `invalid_packages` lists beads to leave alone until their holder reconciles.
3. **Shape the dispatch.** Apply
   [what a PR costs](../../../references/delivery-model.md#what-a-pr-costs)
   before claiming anything.
   - A queue entry with `package` is a planned package: take it whole, or a
     dependency-closed part with `--only` when the whole would pass the review
     ceiling.
   - Unlabelled ready beads of the epic that share files, a contract or a
     fixture belong in one package: label them `package:<name>`, re-rank, and
     take the unit. One worktree and PR per bead is the exception, for a bead
     that is a full reviewable story alone.
   - Check each packet per [Step 2](delivery-steps.md#step-2-form-the-next-cohesive-package).
4. **Claim.** One bead: native `--claim`. A package:

   ```bash
   uv run "$PACKAGE_HELPER" plan --repo-root "$REPO_ROOT" --package "$NAME" --owner "$SPRINT_ID" \
     --packet "<anchor> design: current packet" --out "$STATE_DIR/$ANCHOR.delivery.json"
   uv run "$PACKAGE_HELPER" claim --delivery-file "$STATE_DIR/$ANCHOR.delivery.json" \
     --repo-root "$REPO_ROOT" --journal "$STATE_DIR/$ANCHOR.journal.json"
   ```

   The anchor is in the `plan` output. A refused plan or a lost claim
   dispatches nothing: re-rank.
5. **Dispatch.** Create the worktree per
   [Step 3](delivery-steps.md#step-3-claim-publish-current-packet-and-isolate)
   and hand it to a subworker per
   [Step 4](delivery-steps.md#step-4-continue-the-accountable-owner). Give
   corrections and the next related package to the subworker that already
   holds the context, before starting a fresh one.
6. **Review, from medium complexity up.** A package with any member at
   `complexity:medium` or above gets one
   [independent review](../../../references/delivery-model.md#independent-review)
   at its exact head: a fresh `th-engineering` subagent that wrote none of it,
   briefed to refute the acceptance. No review bead is created; the receipt
   goes on the anchor ([Step 5](delivery-steps.md#step-5-review-and-correct)).
   An all-`complexity:low` package skips this and lands on the repository's
   gates. Corrections return to the implementing subworker on the same PR. Start that review early on a risky
   package ([early verification](adversarial-verifier.md)); it is the same
   review, not a second one.
7. **Land and close.** [Step 6](delivery-steps.md#step-6-land-or-wait-with-explicit-state)
   and [Step 7](delivery-steps.md#step-7-per-member-reconciliation-and-safe-cleanup):
   close each member on its own evidence once the source is on the delivery
   base, then `uv run "$SPRINT" cleanup --repo-root "$REPO_ROOT" --id "$SPRINT_ID"`,
   which removes only merged, clean, fully published worktrees.
8. **Wait without idling.** Park anything waiting on CI, the queue, review or
   an owner as `blocked` with its resume event and take the next admitted
   action. While PRs wait, subworkers continue the next commits locally. When
   the queue is empty, work the
   [never-idle ladder](runtime-and-safety.md#never-idle-with-runnable-work)
   inside the epic. If the ladder changes nothing and a technical wait is
   outstanding (CI, merge queue, a review or subworker this sprint started),
   wait for that event here, then return to step 1. The epic is not left
   while one of its PRs can still land without the owner.

## Epic exit

Leave the epic in one of two cases only:

- **Delivered.** Every child is closed and the epic's own acceptance is
  verified against the delivery base: close it. Children closed with the
  acceptance unproved is not delivered; author the missing work and continue.
- **Frontier.** The never-idle ladder changes nothing, no technical wait is
  outstanding, and every remaining item is an owner gate, a live peer's claim
  or an event outside the sprint's control. Record each on its bead with its
  resume event. Do not hold an epic to wait on a human.

Stop or park every subworker, publish its commits, then:

```bash
uv run "$SPRINT" finish --repo-root "$REPO_ROOT" --id "$SPRINT_ID"
```

`finish` releases packages through their journals, returns `in_progress`
beads to `open`, leaves `blocked` beads blocked with their PR reference for
the next sprint's review queue, releases the epic and deregisters. Exit 1
lists what it `retained` and why; resolve or report each entry. Run it on
every exit path, including an owner stop and an unrecoverable tracker fault.

## Next epic

**Only under [project-autopilot](../../project-autopilot/SKILL.md)**, bound
loose work to one selected package. After normal `finish` and reporting,
return delivery evidence or the frontier to the caller. Its checkpoint
owns scanning, compaction cadence and choosing the next sprint in place
of the standalone chaining and session-end rules below.

Finishing an epic does not automatically end the session. **After `finish`**,
whenever the epic just left was **delivered** (not a frontier exit), resolve
`<th-projects>` from this loaded package and run:

```bash
bash <th-projects>/subskills/project-shape/scripts/shape-scan.sh "$REPO_ROOT"
```

If `EXECUTABLE_SHAPE=OVERGROWN` **or** this session has delivered **2** epics
(unless the human owner explicitly instructed chaining past compaction), check
`bd -C "$REPO_ROOT" recall last-compaction` (when `.beads/` exists):
- If `OVERGROWN` is already tracked by `status=cut-sheet-pending` (`packet=<path>`)
  and this session has delivered fewer than 2 epics, note the pending Cut Sheet
  in the handover instead of asking for a duplicate compaction run, and take the
  next epic unless the owner paused on it.
- Otherwise, stop chaining: end the session with status `COMPACTION DUE`,
  include the `## Executability and Size` block and Machine Check summary in the
  final report, and point the owner at [`../../compact/SKILL.md`](../../compact/SKILL.md)
  (or the pending `packet=<path>` when `cut-sheet-pending`).

Otherwise, run `start` again without `--id` and without
`--epic`: a new sprint, a new id, the next free epic. Keep the one-line outcome
of the epic just left for the final report, skip the cleanup preflight unless
`status` shows something to recover, and re-enter the cycle.

`start` takes the best-ranked epic with ready work, which can be one this
session already left at a frontier. If a fresh rank shows nothing in it has
become runnable, `finish` that sprint and `start --epic <id>` on the next
entry of the ranker's `sprint_epics` that this session has not left. Do not
cycle on a frontier epic.

## Session end

The session ends only when one of these holds:

- `start` returns `loose: true` and the standalone queue is empty or worked
  out.
- Every epic `sprint_epics` still offers is one this session already left at
  a frontier, and a fresh rank shows nothing in them has become runnable.
- A delivered epic triggered `COMPACTION DUE` (`shape-scan.sh` reported
  `EXECUTABLE_SHAPE=OVERGROWN`, or the session delivered 2 epics without an
  owner override to keep chaining).
- The owner stops the session or limited it to a named epic or count.
- A tracker or repository fault survives diagnosis and the
  [known errors](../../../references/known-errors.md).

Anything else is a reason to keep going.

## Handover and report

Write no handover or progress file. `sprint.py status` rebuilds the resumable
picture from the tracker, git and the journals, so it is right whenever it is
read. Record only what those cannot hold, a decision and its reason, in the
notes of the bead it concerns.

The final report, for a reader who has not seen the session, covers every
epic the session took, in order: the epic and whether its acceptance is met
or what remains; each package with members, PR and state; PRs per closed
bead, with the reason for any above one; held owner PRs
(`owner_merge_inventory`); what `finish` released, retained and removed; and
the next action with its resume event. It ends with which
[session end](#session-end) condition was met.
