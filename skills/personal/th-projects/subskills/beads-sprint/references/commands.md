# Commands

Use this file for quick lookup. It is not required reading before every run.

## Claim And Heartbeat Checklist

Repeat this during the run:

Before any `bd` mutation: confirm you are the bead's `assignee`, renew the stall
heartbeat if near expiry, then mutate.

Coordinator responsibilities:
- pass `--actor "$COORDINATOR_ID"` on every `bd` command and renew the
  registry entry with `coordinator_registry.py register` on every wake
  (`runtime-and-safety.md` → "Parallel Coordinators")
- claim atomically with `bd --actor "$COORDINATOR_ID" update <id> --claim`
  (sets `assignee` + `in_progress`)
- check `assignee` (not a lease token) to decide whether a bead is yours
- renew the stall heartbeat at the checkpoints in `runtime-and-safety.md`
  (TTL, cadence, and the skip-if-recently-renewed rule are canonical there)
- write the heartbeat only with `uv run scripts/coordinator_registry.py heartbeat
  --repo-root "$REPO_ROOT" --id "$COORDINATOR_ID" --bead <id>`; never hand-edit
  the block or append a second one
- wake on useful events; renew registry for the bounded fallback wait

For multi-bead claims/recovery/closure plans use
[delivery_package.py](../../../scripts/delivery_package.py), not a bulk native
claim. [Delivery model](../../../references/delivery-model.md) owns canonical
manifest association, guarded journal recovery and individual acceptance closure.

## Session Completion Checklist

```bash
# 1. Verify all workers finished or cleaned up
bd worktree list

# 2. Release stale claims only after verifying the holder is dead (no live
#    registration, expired heartbeat), with the guarded update in
#    runtime-and-safety.md → "Parallel Coordinators"
bd list --status=in_progress --json | jq -c '[.[] | {id, title, assignee}]'

# 3. Deregister this coordinator (from the package directory)
uv run scripts/coordinator_registry.py deregister --repo-root "$REPO_ROOT" --id "$COORDINATOR_ID"

# 4. Verify Dolt DB is healthy
bd dolt status

# 5. Push everything
git pull --rebase && git push
git status
```

Codex add-on:
- close completed or unused subagents so thread limits do not block future
  dispatches

## bd Quick Reference

Pipe every listing through a `jq` field projection per
`../../../references/token-efficiency.md`; the projections below are the
default coordinator views.

| Action | Command |
|---|---|
| Start / resume / status / finish a sprint | `uv run scripts/sprint.py start\|status\|cleanup\|finish --repo-root "$REPO_ROOT" [--id "$COORDINATOR_ID"]` (module docstring owns the contract) |
| Ranked ready work | `uv run scripts/rank_ready_work.py --repo-root "$REPO_ROOT" --sprint --coordinator "$COORDINATOR_ID" --scope-epic "$EPIC" --review-state-file "$REVIEW_STATE_FILE"` (from the package directory; Step 1 explains the envelope) |
| Manifest for a planned package | `uv run ../../scripts/delivery_package.py plan --repo-root "$REPO_ROOT" --package <name> --owner "$COORDINATOR_ID" --packet "<locator>" --out <state_dir>/<anchor>.delivery.json` |
| Register / renew | `uv run scripts/coordinator_registry.py register --repo-root "$REPO_ROOT" --id "$COORDINATOR_ID" --wake-minutes <n> [--startup] [--extra-lanes <k>]` |
| Epic progress | `bd epic status --json \| jq -c '[.[] \| {id: .epic.id, closed: .closed_children, total: .total_children}]'` |
| Live coordinators | `bd kv list --json \| jq -c 'with_entries(select(.key \| startswith("beads.coordinator.")))'` |
| All open | `bd list --status=open --json \| jq -c '[.[] \| {id, title, priority, type, labels, assignee}]'` (prefix with `bd -C /path/to/rig` if outside target rig) |
| PR-review issues | `bd list --status=blocked --label pr-review --json \| jq -c '[.[] \| {id, title, labels, assignee, external_ref}]'` |
| PR-review-task issues | `bd list --status=blocked --label pr-review-task --json \| jq -c '[.[] \| {id, title, labels, assignee, external_ref}]'` |
| Issue detail | `bd show <id> --json \| jq '.[0] \| {id, title, status, assignee, labels, external_ref}'` (workers add `description`, `acceptance_criteria`, `notes`, `design`) |
| Check PR state | `gh pr view <number> --json state,mergedAt,createdAt` |
| Find PR by worker branch | `gh pr list --state open --head "agent/<id>" --json number,url,createdAt` |
| Create issue | `bd --actor "$COORDINATOR_ID" create "<title>" --description "<desc>" -t <type> -p <priority> [--parent <epic-id>] --json` |
| Claim issue | `bd --actor "$COORDINATOR_ID" update <id> --claim --json` (atomic; sets `assignee` + `in_progress`), then `coordinator_registry.py heartbeat --bead <id>` |
| Release issue | `bd --actor "$COORDINATOR_ID" unclaim <id> --reason "<why>"` (clears the assignee and reopens it) |
| Adopt a dead peer's bead | guarded `bd --actor "$COORDINATOR_ID" update <id> --if-assignee '<old>' --if-status <status> …`; exit 13 means a peer won (`runtime-and-safety.md` → "Adopt the dead, guarded") |
| Evaluate outcome closure | Compare original accepted outcome and runtime/activation proof; child counts alone never authorize closure |
| Stamp readiness rejection | `bd --actor "$COORDINATOR_ID" update <id> --add-label needs-shaping --append-notes "dispatch-readiness <date> <COORDINATOR_ID>: missing <fields>"` (see the readiness gate in `coordinator-loop.md`) |
| Shaped beads awaiting re-check | `bd list --label needs-shaping --json \| jq -c '[.[] \| {id, title, labels}]'` |
| Block review issue | `bd --actor "$COORDINATOR_ID" update <id> --status blocked --json` |
| Close issue | `bd --actor "$COORDINATOR_ID" close <id> --reason "<reason>"` |
| Add dependency | `bd --actor "$COORDINATOR_ID" dep add <issue> <depends-on>` |
| Children | `bd children <id> --json` |
| Blocked | `bd blocked --json` (cross-rig: `bd -C /path/to/rig list --status=blocked`) |
| Dolt server status | `bd dolt status` |
| Dolt version control | `bd vc status` |
