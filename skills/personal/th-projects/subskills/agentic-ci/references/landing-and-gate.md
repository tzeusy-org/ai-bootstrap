# Landing and Gate

The two commands that decide what reaches the landing branch. `LANDING` below
means `main` for a project that is not production-sensitive, or the chosen
feature or integration branch for a production-sensitive one (see the
applicability table in [the subskill](../SKILL.md)). Command names are roles;
expose them through the project's own task runner (for example `just land`,
`make land`, `npm run land`, a PowerShell script).

Write both tools in a language that runs on every supported developer OS.
Where an invariant names a POSIX mechanism, use the platform's equivalent
that gives the same guarantee.

## 1. Single-route landing (`land`)

`land` is the only development route to `LANDING`. Never force-push it, never
create merge commits on it, never push around `land`.

1. **Pre-flight hygiene.** Refuse when on `LANDING`, on a detached `HEAD`, or
   with any uncommitted or untracked file. Check untracked files explicitly,
   whatever the caller's git config. Ignore caller repository-selecting git
   environment variables (`GIT_DIR`, `GIT_WORK_TREE`, `GIT_INDEX_FILE` and
   similar) and disable replace refs (`GIT_NO_REPLACE_OBJECTS=1`).
2. **Governance trailers**, checked before rewriting the branch and again
   after rebase:
   - The tip commit carries `Review: none — <reason>` or
     `Review: <N> round(s) — <summary>`.
   - Refuse `Review: none` when the diff touches high-risk tooling (the gate,
     the landing tool, the test runner or harness, task-runner config) or
     deletes, moves or renames a test file.
   - When requirements are tracked in-repo: require `Scope-Review:` whenever
     new requirement IDs appear (fresh-context check for duplication, overlap,
     cost versus value and spec fidelity), and `Removes-Requirements:` naming
     every removed ID, which catches branches built on stale specs.
3. **Clone-local serialization.** Take an exclusive OS file lock on a file in
   the git common directory (`git rev-parse --git-common-dir`), shared by all
   worktrees of the clone, from before integration through push, so local
   landings queue instead of invalidating each other's gate runs. Make the
   lock handle non-inheritable so git, the gate and tests never hold it.
   Report lock wait time separately from gate time.
4. **Integrate and squash.** Fetch `LANDING` into a private ref; never
   overwrite `FETCH_HEAD`. Rebase onto it; on conflict or error, abort and
   restore the branch untouched. Squash a multi-commit branch into one commit
   on top of `LANDING` before gating, keeping the tip's subject, author, body
   and trailers and listing earlier subjects. Every commit on `LANDING` is
   then a tree the gate judged, and bisect never meets an unjudged commit.
5. **Gate the exact commit.** Extract the gate from that commit's git objects
   (`git show <commit>:tools/gate` or equivalent), not the working tree, and
   run it on that commit. Require both exit status 0 and a recorded gate-pass
   marker for that commit's tree hash, which catches truncated or no-op gate
   scripts.
6. **Fast-forward push with bounded retry.** Push only that commit as a plain
   fast-forward (`git push origin <commit>:refs/heads/LANDING`). If `LANDING`
   moved during the gate, repeat from step 4 on the new tip, up to a bound
   such as 5 attempts. If the push was rejected while `LANDING` did not move,
   fail at once with the remote error. Move the local work branch to the
   landed commit only after the push succeeds. If the branch gained commits
   meanwhile, leave them and print the exact `git rebase --onto` command.

For a production-sensitive project `land` delivers to the feature or
integration branch only. Promotion to protected `main` follows the
repository's existing PR and release gates, and the promoted tip still passes
the same gate.

## 2. Hermetic committed-tree gate (`gate`)

`gate [--no-dep-cache] [--no-reuse] [COMMIT]` is the sole authoritative
verdict for a commit.

### Committed tree only

Refuse dirty worktrees and trees containing submodules. Export the target
commit's tree into an ephemeral directory from git objects alone (for example
`git archive` or reading blobs directly), ignoring local git config,
attributes, checkout filters, replace refs, untracked and ignored files. Leave
the caller's worktree and index untouched.

### Clean, deterministic, offline execution

- Start from an empty environment plus a fixed allowlist. Point the home
  directory at an empty per-run directory (`HOME`, `USERPROFILE` or the
  platform equivalent). Ignore caller `CDPATH`, personal linter, compiler and
  package-manager config, and compiler-flag overrides.
- Pin toolchains in a committed manifest. Fail closed when the host version
  or components differ; never download or auto-install during a gate.
- Run fully offline with locked dependencies verified against committed
  lockfile hashes (for example `cargo --locked --offline`,
  `npm ci --offline --ignore-scripts`, `pip install --require-hashes
  --no-index`, `go mod verify` with `GOFLAGS=-mod=mod GOPROXY=off`). Fail
  closed on a missing or corrupt cache without mutating it.

### Phased parallel execution under a CPU budget

Shared hosts run many gates at once, so each gate takes a bounded share.

- **Phase 1 (parallel):** lint every executable script and source file;
  workspace, type and build checks; test compilation; secondary builds such
  as a frontend. Partition job counts to fractions of available CPUs (for
  example half for test builds, a quarter for lint and check). Use separate
  build directories where tools would otherwise serialize on a lock.
- **Phase 2 (parallel, after Phase 1):** static guards — requirement
  traceability, layer and dependency direction from offline metadata,
  documentation link and anchor integrity, release-compatibility baselines,
  replay of committed staging run files.
- **Phase 3:** the full suite, reusing Phase 1 artifacts so tests never
  contend on the build tool's lock.
- Cross-check the runner's exit status against exactly one strict summary
  line (for example `N file(s), 0 failed, ...`). Fail on disagreement, a
  missing or duplicate summary, or zero files executed.

### Deterministic cost checks, advisory wall-clock budgets

- Never assert wall-clock time inside the gate; loaded shared hosts make it
  flaky. Enforce performance invariants by counted bounds: durable syncs,
  storage reads, allocations, spawned processes or threads. Timed latency and
  throughput benchmarks run outside the gate.
- Track wall-clock as advisory health: seconds for the edit loop
  (`test <filter>`), about 60 s for a full gate. Warn at 80% of budget on
  full runs to trigger curation; never fail the verdict for the warning.
- Enforce a per-file timeout (for example 5× budget) to catch hangs. Callers
  may lower limits to stress-test; refuse attempts to raise them above the
  defaults.
