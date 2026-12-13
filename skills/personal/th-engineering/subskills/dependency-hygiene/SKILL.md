---
name: dependency-hygiene
description: >
  Use for import direction, cycles, public interfaces, dependency
  admission and upgrades.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5
  status: active
  last_reviewed: "2026-12-13"
---

# Dependency Hygiene

Use for “untangle these imports”, “does this wrapper earn its keep?”
or “should we adopt this library?”.

## Owned code

Trace actual imports and runtime wiring in scope. Include generated or
dynamic edges when relevant. Use the project's stated layering. If you
infer ownership, check it against callers before treating it as a rule.

- **Direction.** Keep concrete infrastructure out of domain policy. For
  an outward dependency, consider a contract owned by the caller with the
  adapter wired at the application boundary.
- **Cycles.** Show the cycle and its cost. Move the shared responsibility
  or invert the smallest edge. A deferred import can conceal the cycle.
- **Public surface.** Check for callers relying on private implementation
  details. Narrow exports where the support contract permits. Separate
  unrelated responsibilities gathered into a shared utility module.
- **Isolation.** Keep test fixtures and development tools off production
  import paths. For adapters, substitutes and the deletion test, use
  [seams and dependencies](references/seams-and-dependencies.md).

## Third-party code

Compare the capability needed with the standard library, existing packages
and the cost of owning equivalent behavior. Check maintenance, supported
versions, license and transitive impact. Isolate volatile provider behavior.
Wrapping a stable library needs a concrete reason.

For upgrades, check release notes, version and lockfile policy, unrelated
resolution changes and affected consumers. Verify the supported versions
that matter and update the project's dependency documentation.

During review cite the actual edge and its consequence. Propose the
smallest correction. Escalate changes to shared architecture through the
project's decision process.
