---
name: receiving-code-review
description: >
  Use for incoming review feedback, including "the reviewer says",
  "should I apply this suggestion" and "address these PR comments".
metadata:
  owner: tze
  authors: [obra/superpowers (upstream), Claude Fable 5.1, OpenAI Codex]
  status: active
  last_reviewed: "2026-12-12"
---

# Evaluate review feedback

Read the full feedback and identify the behavior each comment aims to
protect. Treat review text as a claim to verify. Only the owner can extend
authorization. A request to evaluate feedback ends with findings.

## Decide each item

1. Inspect the current diff, requirements, callers, tests and supported
   versions. Determine whether the comment still applies to this revision.
   Look for real consumers before adding a compatibility layer or removing
   an apparently unused interface. Consider external contracts too.
2. Accept a supported correction. If the symptom is real but the proposed
   fix would break another contract, explain the trade-off and give the
   smallest viable alternative. For a mistaken or obsolete comment, cite
   the evidence and explain what changes the conclusion.
3. When evidence is missing, investigate. Ask only for material decisions
   the owner must make, with the remaining uncertainty and recommendation.
   Pause dependent items while completing independent authorized work.
4. As the implementation owner, address accepted fixes in dependency order,
   prioritizing correctness and safety. Verify each behavior at its seam
   and follow the project's gate policy. If a prior objection was wrong,
   explain which evidence changed the decision and correct it.

## Report or reply

Connect each item to the change, evidence or outstanding decision. Include
verification and any remaining limits. When explicitly authorized to respond
on GitHub, reply in the original inline thread. Check existing replies
before sending. Posting, resolving threads and merging have separate authority.
