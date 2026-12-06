# Sprint cycle

The loop one session runs on one epic. The
[delivery model](../../../references/delivery-model.md) owns units, packages,
PR sizing and evidence; [delivery steps](coordinator-loop.md) hold the detail
of each numbered step named here. Resolve `SPRINT` to this package's absolute
`scripts/sprint.py`, `RANK` to `scripts/rank_ready_work.py` and
`PACKAGE_HELPER` to the package root's `scripts/delivery_package.py`.

## Start

Resolve `REPO_ROOT` from the shared Git common directory, read the target
`AGENTS.md`/`CLAUDE.md`, and leave existing dirt alone.

```bash
uv run "$SPRINT" start --repo-root "$REPO_ROOT" --runtime claude [--epic <id>]
```

Keep `sprint_id` (`SPRINT_ID`, also `COORDINATOR_ID` in the other references),
`epic` and `state_dir` from its output. The epic is now this sprint's: peers
skip its ready work while this session's registration is live. Exit 3 means
the id is already live; a new session mints a new id.

- `loose: true` means no epic was free. Work only queue entries whose
  `outcome` is null (standalone beads), and finish when none remains.
- Resuming: `start --id "$SPRINT_ID"`, then `status`, then continue the cycle
  at the step the status shows (open PR → reconcile; dirty worktree → resume
  its subworker; nothing held → admit).

Run [beads-cleanup](../../beads-cleanup/SKILL.md) once. Act only on findings
about beads this sprint holds or may adopt under
[guarded adoption](runtime-and-safety.md#parallel-coordinators); the rest
belong to their holders.

## Cycle

Repeat until the exit condition. Renew liveness each pass with
`coordinator_registry.py register --wake-minutes <planned wait>`.

1. **Reconcile.** Run [Step 0](coordinator-loop.md#step-0-reconcile-changed-delivery-state)
   for PRs this sprint holds and save the normalization as `REVIEW_STATE_FILE`.
2. **Admit.**

   ```bash
   uv run "$RANK" --repo-root "$REPO_ROOT" --coordinator "$SPRINT_ID" --sprint \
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
   - Check each packet per [Step 2](coordinator-loop.md#step-2-form-the-next-cohesive-package).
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
   [Step 3](coordinator-loop.md#step-3-claim-publish-current-packet-and-isolate)
   and hand it to a subworker per
   [Step 4](coordinator-loop.md#step-4-continue-the-accountable-owner). Give
   corrections and the next related package to the subworker that already
   holds the context, before starting a fresh one.
6. **Review, from medium complexity up.** A package with any member at
   `complexity:medium` or above gets one
   [independent review](../../../references/delivery-model.md#independent-review)
   at its exact head: a fresh `th-engineering` subagent that wrote none of it,
   briefed to refute the acceptance. No review bead is created; the receipt
   goes on the anchor ([Step 5](coordinator-loop.md#step-5-review-and-correct)).
   An all-`complexity:low` package skips this and lands on the repository's
   gates. Corrections return to the implementing subworker on the same PR. Start that review early on a risky
   package ([early verification](adversarial-verifier.md)); it is the same
   review, not a second one.
7. **Land and close.** [Step 6](coordinator-loop.md#step-6-land-or-wait-with-explicit-state)
   and [Step 7](coordinator-loop.md#step-7-per-member-reconciliation-and-safe-cleanup):
   close each member on its own evidence once the source is on the delivery
   base, then `uv run "$SPRINT" cleanup --repo-root "$REPO_ROOT" --id "$SPRINT_ID"`,
   which removes only merged, clean, fully published worktrees.
8. **Wait without idling.** Park anything waiting on CI, the queue, review or
   an owner as `blocked` with its resume event and take the next admitted
   action. While PRs wait, subworkers continue the next commits locally. When
   the queue is empty, work the
   [never-idle ladder](runtime-and-safety.md#never-idle-with-runnable-work)
   inside the epic before waiting on an event.

## Exit

Leave when the epic is delivered (every child closed and the epic's own
acceptance verified: close it), or when nothing in it can run and what
remains is an owner gate, a live peer's claim or an external event. Do not
hold an epic to wait on a human.

Stop or park every subworker, publish its commits, then:

```bash
uv run "$SPRINT" finish --repo-root "$REPO_ROOT" --id "$SPRINT_ID"
```

`finish` releases packages through their journals, returns `in_progress`
beads to `open`, leaves `blocked` beads blocked with their PR reference for
the next sprint's review queue, releases the epic and deregisters. Exit 1
lists what it `retained` and why; resolve or report each entry. Run it on
every exit path, including an owner stop and an unrecoverable tracker fault.
To continue with another epic, `start` again: a new sprint, a new id.

## Handover and report

Write no handover or progress file. `sprint.py status` rebuilds the resumable
picture from the tracker, git and the journals, so it is right whenever it is
read. Record only what those cannot hold, a decision and its reason, in the
notes of the bead it concerns.

The final report, for a reader who has not seen the session: the epic and
whether its acceptance is met or what remains; each package with members, PR
and state; PRs per closed bead, with the reason for any above one; held owner
PRs (`owner_merge_inventory`); what `finish` released, retained and removed;
and the next action with its resume event.
