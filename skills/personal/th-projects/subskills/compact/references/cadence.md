# Compaction checkpoints

Read only the calling workflow's section. Resolve `PKG` to the th-projects
directory and `REPO_ROOT` to the project root. Use the current
[scanner](../../project-shape/scripts/shape-scan.sh). When Beads is present
read `bd -C "$REPO_ROOT" recall last-compaction`. Preserve a pending Cut Sheet
(`status=cut-sheet-pending`, `packet=<path>`) and surface its path. Never
overwrite or duplicate the packet. [Compact](../SKILL.md) owns cuts and
checkpoint writes. Only the human owner can override a stop.

## Standalone sprint

After a delivered epic run
`bash "$PKG/subskills/project-shape/scripts/shape-scan.sh" --telemetry "$REPO_ROOT"`.
Skip frontier exits. Unless the owner explicitly authorized chaining past
compaction, return **COMPACTION DUE** when either holds:

- At least **two epics** have been closed across sessions since the newer of
  `last_full=` (in `last-compaction`) and the latest `compact(full):` commit
  date — count with:
  ```bash
  bd -C "$REPO_ROOT" list --type epic --status closed --closed-after <YYYY-MM-DD> \
    --brief --json --limit 50 \
    | jq '(if type == "object" and (.data | type == "array") then .data else . end) | length'
  ```
  (if no prior full-compaction checkpoint exists yet, fall back to at least two
  epics delivered in this session). This holds even with a pending packet.
- `EXECUTABLE_SHAPE=OVERGROWN` **or** `DRAG_FLAGS != none` (`apparatus-tax`,
  `epic-sprawl`, `stale-prs`), and the finding is not already covered by a
  pending packet.

Otherwise continue unless the owner paused work. Include pending items in
the handover. Autopilot owns its own checkpoint instead of this one.

## Vision pursuit

Before ideation run
`bash "$PKG/subskills/project-shape/scripts/shape-scan.sh" --telemetry "$REPO_ROOT"`.
A pending packet stops pursuit first. Surface it through
`questionnaire_web.py status <path>` or `ingest <path>`.

Otherwise count landed pursuit dossiers since the newer of `last_full=` and
`git -C "$REPO_ROOT" log -n 1 --grep='^compact(full):' --format='%ci %H'`.
Count all dossiers if neither exists. Governance passes do not reset this
count. Stop for full compaction on `EXECUTABLE_SHAPE=OVERGROWN` (including
stale changes), `DRAG_FLAGS != none`, or more than two dossiers. Name this
rule and file when stopping. Either stop requires explicit owner override to
proceed.

## Autopilot

At entry and after each move use the [checkpoint helper](../../project-autopilot/scripts/checkpoint.py)
for the minimum review depth. Count delivered sprints since the last completed
pass, including earlier sessions, from handover and sprint evidence. Set
`scan` to a fresh temporary file outside the repo.

```bash
bash "$PKG/subskills/project-shape/scripts/shape-scan.sh" --telemetry "$REPO_ROOT" >"$scan" &&
  uv run "$PKG/subskills/project-autopilot/scripts/checkpoint.py" "$scan" --delivered "$delivered"
```

Add `--milestone` once at milestone close and `--spec-growth` for added
obligations or process even when counts fell. Supply `--reviewed "$prior_scan"`
only for a post-pass scan of the same project and scanner. Verify ancestry
and changed causes against `last-compaction`. Reconstruct from a clean
temporary checkout if needed. Omit the baseline if uncertain or if equal
counts hide new causes. Inspect unknown metrics manually. On scan failure,
inspect the changed surface before proceeding and restore reliable evidence.
Remove temporary scans and checkouts on exit.

- **check** retains the user-path check. Stable assessed warnings alone
  need no repeat pass.
- **governance** runs one focused pass after two deliveries, growth or new
  citation gaps. Use this minimum for missing delivery history or observed
  process friction even with a clean scan.
- **full** runs `compact --full` at milestone close, new or worsening
  overgrowth or `DRAG_FLAGS` (`apparatus-tax`, `epic-sprawl`, `stale-prs`),
  repeated friction, dark code, high apparatus cost or explicit COMPACTION DUE.

Rescan after cuts without recursing. Reset the delivery count only after a
completed pass. Carry blocked review forward and continue independent work.
