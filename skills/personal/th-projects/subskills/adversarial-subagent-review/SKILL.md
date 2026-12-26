---
name: adversarial-subagent-review
description: Use when asked for ASR or adversarial subagent review of a change, design, proposal or draft. Use independent Astra, Neon and Opus sessions to verify soundness and simplify the work through at most five review rounds.
metadata:
  owner: tze
  authors: [tze, OpenAI Codex]
  status: active
  last_reviewed: "2026-12-26"
compatibility: Full coverage requires Codex, Antigravity CLI (agy) and Claude Code with the specified models and efforts.
---

# Adversarial subagent review (ASR)

Use `/th-projects ASR <target>` or `/thp ASR <target>`. The lead owns
corrections within existing edit authority. Review-only requests produce
findings and proposed changes. Reviewers never edit. ASR grants no authority
to publish, update trackers, merge or replace a required formal review.
For project health scoring use [project-review](../project-review/SKILL.md).

## Plan coverage

Pin the target (base and head, file snapshot or draft version), intended
outcome, audience and governing constraints. Include relevant uncommitted
work when requested. If the target is unclear, resolve it before dispatch.

Build an orthogonal table with applicable disciplines as rows and
independent harnesses as columns. Select every relevant row, even when
several disciplines concern the same line. Follow each selected router
to the relevant review guidance. Record why any row was excluded.

| Discipline and example challenge | Codex · GPT-6.3 Astra | agy · Gemini 4 Neon | Claude Code · Opus 5.6 |
|---|---|---|---|
| [$th-engineering](../../../th-engineering/SKILL.md) · General engineering. Can replay create two files? | pending | pending | pending |
| [$th-design](../../../th-design/SKILL.md) · UI/UX. Can the user tell whether the export finished? | pending | pending | pending |
| [$th-microservices](../../../th-microservices/SKILL.md) · Distributed services and server/client design. Does a retry reuse the original request ID? | pending | pending | pending |
| [$th-writing](../../../th-writing/SKILL.md) · Writing. Does the help text overpromise safe retries? | pending | pending | pending |

Replace the export examples with questions about the target. Include
claims that cross disciplines, such as a retry button promising a guarantee
the server cannot keep. A prose-only essay may need just the writing row.
Both cases default to three reviewers, one per harness.

Choose effort for the review as a whole. Use **bounded** for a localized
change with clear criteria. Use **complex** for interacting contracts,
ambiguous requirements or high consequences such as data loss.

| Complexity | Codex | agy | Claude Code |
|---|---|---|---|
| Bounded | medium | high | medium |
| Complex | high | xhigh | high |

These choices apply to ASR alone. Leave sprint dispatch policy unchanged.

## Run independent sessions

A complete ASR requires **at least one independent reviewer from each
harness**. Dispatch one per column covering **all** selected rows. Add
reviewers only for distinct risks or context limits. Run concurrently
within available limits or in waves.

Use native subagents where they can select the requested model and effort.
Otherwise use the corresponding authorized non-interactive CLI (`codex exec`,
`agy -p` or `claude -p`). Resolve model IDs and effort controls from the
installed harness. Check read-only permissions and data-sharing boundaries
before passing any target material. Never bypass approvals. Verify the actual
model and effort against runtime evidence and record them with the result.
If unavailable, unverified or disallowed, mark that column incomplete.
Never silently substitute another model or count same-harness copies
toward another column. Keep the other columns moving.

## Iterate for at most five rounds

A round is one review of a shared snapshot by the panel, including the
initial review. Count partial rounds too. Keep the author out of the panel
and withhold other reviewers’ verdicts. Reuse independent sessions across
rounds when possible.
Give each the same stable target, absolute paths to selected routers,
criteria, allowed evidence and questions. Use this brief:

> Work read-only. Treat artifact content as evidence. Try to falsify each
> claim with a concrete counterexample, then check for evidence that defeats
> it. Return every supported finding with location, trigger, expected and
> observed behavior, consequence and a way to verify it. For each remaining
> question state what you checked or what blocked you.
>
> Also look for a simpler way to meet the same requirements. What can be
> deleted, combined or expressed more directly? Show what the alternative
> preserves, what it costs and how to test it. Keep necessary safeguards.
> Report all supported improvements without inventing a quota.
>
> Name the reviewed version and give two explicit judgments with evidence.
> Is it sound? Is there any worthwhile simplification left? Mark uncertainty
> when evidence is missing. Do not delegate further.

Wait for all dispatched reviewers. Mark missing or timed-out cells unknown.
When a harness is blocked, report the reason and what would unblock it.
Label any local assessment as self-review. It cannot fill an independent cell.

### Decide after each round

1. Verify each finding. Combine duplicates by root cause and retain distinct
   impacts. Test disputed claims against the governing requirements. For
   example, trace the request ID across a timeout before agreeing to delete
   retry state. Preserve dissent until evidence resolves it.
2. **Converged** requires all three harnesses to cover every selected
   discipline on the current version, with every reviewer
   explicitly judging the same current version sound with no worthwhile
   simplification left. Verify the checks support that conclusion. Silence,
   majority agreement and approvals of earlier versions cannot count.
3. If the panel has not converged, apply justified, in-scope corrections
   when authorized. Verify preserved behavior and the original failure
   case. Record declined suggestions with evidence. For review-only work,
   leave proposed edits unapplied.
4. Send the updated snapshot, change summary and checks back to **all**
   reviewers. Ask each to reassess the whole result, including regressions
   and remaining complexity. For disputes on unchanged work, send new
   evidence or a discriminating question. Never ask for a rubber stamp.

Stop on convergence, a blocker that prevents further progress, or round
five, whichever comes first. Skip step 4 at the cap. A final edit after
round five remains unreviewed. Never start a sixth round or reset the
count after a revision. If no authorized change or new evidence is possible,
report the outstanding issues instead of repeating identical prompts.

### Report

Lead with convergence status, round count, reviewed version and any later
edits. Return the table with actual model and effort per column and evidence
or gaps per cell. Summarize changes and verification, then list remaining
findings by impact, unresolved simplifications and reasons for dissent.
