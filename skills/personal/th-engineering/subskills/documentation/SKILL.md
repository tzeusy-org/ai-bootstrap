---
name: documentation
description: >
  Use to write or audit a codebase README, docs site, API reference,
  interface contract or architecture guide.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5
  status: active
  last_reviewed: "2026-12-13"
---

# Documentation

Use for “document this service”, “audit the docs for drift” or “explain
this API's failure behavior”. For project governance use `/th-projects`.
For skill packages use [skill-standards](../skill-standards/SKILL.md).

## For a change

Identify the reader and the decision or task the document supports.
Trace affected claims to the source and update them with the change.

- **Document the contract.** Cite the interface, schema or configuration
  that makes a claim true. Prefer stable paths and symbols over line
  numbers. A behavior-preserving refactor should leave the claim true.
- **Keep meaning close to use.** Document caller-visible effects, state,
  idempotency, failure and relevant concurrency at the interface. Use
  [interface semantics](references/interface-semantics.md) where the
  signature leaves real questions. Skip boilerplate for pure helpers.
- **Write current intent.** Replace stale instructions in place. History
  belongs in version control or a designated archive. If a claim cannot
  yet be resolved, mark it stale with the conflicting evidence.
- **Verify as a reader.** Try the documented path with isolated inputs.
  Compare examples with observed output. Regenerate derived pages from
  their source, check links and inspect the rendered result. Identify
  unverified steps. Keep credentials out of examples.

## For a broader audit

Check whether a newcomer can establish purpose, audience, scope and the
first successful use from the README. Keep architecture in one discoverable
home. Where a diagram explains relationships better, use real components
and event names. Keep [Excalidraw](../../../th-design/subskills/excalidraw-diagram/SKILL.md) source
beside the render or use the project's diagram format.

For generated reference sites, inspect the published view for useful
examples and failure semantics. State the maintenance rule at the docs
entry point. Open each living catalog with who updates it and when.

State sampling limits. Cite both doc and code locations for discrepancies.
Prioritize by consequence to readers. A wrong recovery command can
matter more than a missing overview.
