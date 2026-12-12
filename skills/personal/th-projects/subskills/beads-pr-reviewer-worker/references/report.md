# Reviewer report contract

This report is the only valid ending; never stop on a plan or a question. Only
an external or hard-gated blocker is `blocked-awaiting-coordinator`. Produce
exactly this high-level structure: plain-text scalars, compact JSON arrays.

````text
## PR Reviewer Report: <ISSUE_ID>

Status: merged-pr | merge-queued | held-for-owner | corrections-required | pushed-review-fixes | blocked-awaiting-coordinator | invalid-runtime-context
Issue: <ISSUE_ID>
Original-Issue: <original bead id or unknown>
Branch: <head branch or n/a>
Worktree: <WORKTREE_PATH>
Head-Commit: <git rev-parse HEAD or n/a>
Reviewed-Head-Commit: <exact reviewed head SHA or n/a>
Reviewer-Identity: <runtime agent id and/or GitHub login>
Risk-Tier: high | standard | low
Branch-Pushed: yes | no
PR-URL: <url or n/a>
PR-Number: <number or n/a>
Base-Branch: <branch or n/a>
Merge-Performed: yes | queued | no
PR-Closed: yes | no
Summary: <1-2 sentence description of what was done>

Quality-Gates:
- lint: pass | fail | not-run
- typecheck: pass | fail | not-run
- tests: pass | fail | not-run

Review-Actions-JSON:
```json
[]
```

Discovered-Follow-Ups-JSON:
```json
[]
```

Blockers-JSON:
```json
[]
```
````

Rules:
- use exactly one `Status` value
- `merged-pr` means the PR was merged and confirmed, but no Beads closure was
  performed here
- `merge-queued` means the exact reviewed head passed every merge gate and was
  enqueued with `gh pr merge --squash --auto` (confirmed via an actual
  `mergeQueueEntry`); `Merge-Performed: queued`; the coordinator confirms the
  eventual merge and performs closure
- `held-for-owner` means an OPEN owner hold; `Merge-Performed: no` and
  `PR-Closed: no`; preserve all findings, identity/head/risk and correction
  evidence per the failure protocol (including fresh-independent-review needs)
- `corrections-required` means actionable unresolved threads were returned to
  the original author or recovery worker; the reviewer did not author semantic
  corrections
- `pushed-review-fixes` means exceptional reviewer-authored code was pushed;
  another fresh independent reviewer must assess the new head
- `blocked-awaiting-coordinator` requires at least one blocker object
- `invalid-runtime-context` means bootstrap failed before meaningful review work
- if there are no review actions, follow-ups, or blockers, use `[]`

JSON object schemas:

`Review-Actions-JSON` entries:

```json
{
  "thread_url": "https://github.com/owner/repo/pull/123#discussion_r1",
  "action": "correction-required",
  "summary": "Fail closed when the evidence field is malformed"
}
```

`Discovered-Follow-Ups-JSON` entries:

```json
{
  "title": "Short follow-up title",
  "type": "bug",
  "priority": 2,
  "depends_on": "bd-42",
  "rationale": "Why this should be tracked separately"
}
```

`Blockers-JSON` entries:

```json
{
  "title": "Concrete blocker title",
  "type": "task",
  "priority": 1,
  "depends_on": "bd-42",
  "rationale": "What is blocked and why",
  "unblock_condition": "What must happen before work can resume"
}
```
