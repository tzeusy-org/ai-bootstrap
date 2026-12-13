# GitHub Actions mechanics

Use with [CI discipline](../SKILL.md) for GitHub-specific decisions.
Verify the current repository rules and workflow, including what revision
each job checks out.

## Trigger shape

For a repository using a [merge queue](https://docs.github.com/en/repositories/configuring-branches-and-merges-in-your-repository/configuring-pull-request-merges/managing-a-merge-queue),
run affected work on the PR and broad verification on `merge_group`.
Keep post-merge deployment or coverage publishing separate. These are
fragments for that policy.

```yaml
on:
  pull_request:
    types: [opened, synchronize, reopened, ready_for_review]
  merge_group:
    types: [checks_requested]

concurrency:
  group: ${{ github.workflow }}-${{ github.event_name }}-${{ github.event.pull_request.number || github.run_id }}
  cancel-in-progress: ${{ github.event_name == 'pull_request' }}
```

- Use a distinct group for each queue run. Superseding one PR's work
  should leave other PRs and queue candidates alone. Use distinct workflow
  names to avoid collisions.
- Route draft PRs to cheap checks when policy allows. Test the transition
  to ready. Widen uncertain selections. Check that only documentation
  changes can select a docs-only mode.
- Without a queue, use the repository's final verification path. A
  `push` on main detects issues after landing. It cannot hold a merge.
  Avoid checking the same PR branch on both `push` and `pull_request`.

## Required checks and skips

GitHub treats a [conditionally skipped job](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/control-jobs-with-conditions)
as successful for merging. A [skipped workflow](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)
can leave its required check pending. Trigger a required workflow on all
relevant events, select inside it and validate the result even after a
failed dependency.

Example aggregate for direct dependencies `route`, `guards`, `unit` and
`integration`. Here every queue candidate requires the full set. The
aggregate checks the event independently of the route. Keep expressions
out of the shell source.

```yaml
  verdict:
    if: ${{ always() }}
    needs: [route, guards, unit, integration]
    runs-on: ubuntu-latest
    steps:
      - env:
          NEEDS: ${{ toJSON(needs) }}
          EVENT: ${{ github.event_name }}
          MODE: ${{ needs.route.outputs.mode }}
        shell: bash
        run: |
          case "$EVENT/$MODE" in
            merge_group/full|pull_request/full) must='["route","guards","unit","integration"]' ;;
            pull_request/scoped) must='["route","guards","unit"]' ;;
            pull_request/docs) must='["route"]' ;;
            *) echo "Unexpected event or selection" >&2; exit 1 ;;
          esac
          jq -e --argjson must "$must" '
            . as $n
            | all(.[]; .result == "success" or .result == "skipped")
              and all($must[]; $n[.].result == "success")' <<<"$NEEDS"
```

Test the selector itself. This aggregate cannot detect a misclassified
PR, a missing matrix variant hidden behind one job ID or a test command
that ran zero cases. Check the expected set against actual executions
where those risks apply. Review changes to required checks separately.

## Merge queue behavior

Queue entries test cumulative candidates against the base and earlier
changes. Merge limits govern grouping at landing. They do not combine
builds. Estimate peak job demand from build concurrency and jobs per run,
including competing PR work. A failed entry may force later candidates
to rebuild. Inspect removal policy, timeouts and the setting that allows
later passing groups to cover earlier failures before attributing retries.

## Measurement

Record retrieval time, workflow, event, selection, sample size and window.
Use the [jobs endpoint](https://docs.github.com/en/rest/actions/workflow-jobs)
with [pagination](https://cli.github.com/manual/gh_api). For one run,
set `RUN` to its numeric ID. Capture projected rows privately for large runs.

```bash
gh api --paginate "repos/{owner}/{repo}/actions/runs/$RUN/jobs?per_page=100" --jq '
  .jobs[] | select(.conclusion != "skipped" and .started_at and .completed_at) |
  [.name, .conclusion,
   (if .created_at then ((.started_at|fromdateiso8601) - (.created_at|fromdateiso8601)) else null end),
   ((.completed_at|fromdateiso8601) - (.started_at|fromdateiso8601))] | @tsv'
```

Columns are job, outcome, creation-to-start lag and duration in seconds.
Check dependency waits, approvals and runner availability before calling
the lag runner contention. Use step timings to separate setup from useful
execution. Follow the critical path through parallel jobs. Inspect skips,
missing jobs and earlier attempts separately.

Find possible duplication by branch. Substitute the actual workflow name.

```bash
gh run list --workflow ci.yml --event pull_request --limit 300 \
  --json headBranch,headSha,createdAt --jq '
  group_by(.headBranch)
  | map({branch: .[0].headBranch, runs: length,
         heads: (map(.headSha) | unique | length),
         first: (map(.createdAt) | min), last: (map(.createdAt) | max)})
  | sort_by(-.runs) | .[:15][] | [.branch, .runs, .heads, .first, .last] | @tsv'
```

Resolve same-named branches by repository and PR. Compare events, attempts
and tested trees before counting waste. A new base can justify another
run at the same PR head. A successful run's duration excludes earlier
failures. For time to green, measure from the triggering change to the
last required completion for that candidate, accounting for retries and
reporting still-pending or failed candidates separately.
