---
name: code-readability
description: >
  Use for naming, abstraction, control flow or comments when a change
  works but is hard to understand or maintain.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5
  status: active
  last_reviewed: "2026-12-13"
---

# Code Readability

Use for “simplify this”, “is this abstraction useful?” or “review the
naming”. For general correctness use [engineering-bar](../engineering-bar/SKILL.md).

Identify where a reader could mispredict behavior. Explain the smallest
change that removes that ambiguity. Let project idioms decide matters of
taste and leave formatting to the formatter.

- **Names.** Use one term per concept. Name the domain meaning
  (`overdue_invoices`) instead of the operation (`filtered_list2`).
- **Flow.** Keep the policy decision visible. Extract detail that obscures
  it. Inline forwarding layers that hide the decision. Early returns should
  preserve validation order, error precedence and cleanup.
- **State.** Narrow the lifetime of mutable data. Expose surprising effects
  from hooks, decorators and shared state at the call site.
- **Abstractions.** Identify the rule or translation a layer owns. A
  [real boundary](../dependency-hygiene/references/seams-and-dependencies.md)
  can justify one implementation. Speculative flexibility rarely does.
- **Comments.** Preserve invariants, external constraints and reasons a
  simpler alternative would fail. Remove narration and change history.

After an authorized rewrite, compare old and new behavior on the affected
paths, especially effects skipped or reordered by a simpler branch.
