---
name: agentic-ci
description: >
  Use to set up or audit a repository so many humans and AI agents can land
  changes in parallel without taking correctness on faith: one local gate as
  merge authority, one landing command, hermetic committed-tree checks,
  anti-false-green test discipline, sound clone-local caching, an independent
  post-landing watcher, one-file local staging and reproducible offline
  packaging. Direct landing on main suits projects that are not
  production-sensitive; production-sensitive projects apply it to feature or
  integration branches. Triggers: "set up agentic CI", "let agents land
  directly on main", "make the gate hermetic", "adopt the land/gate posture",
  "our test suite lets agents fake green".
metadata:
  owner: tze
  authors:
    - tze
    - Gemini Neon
    - Claude Opus 5.5
  status: active
  last_reviewed: "2026-12-20"
---

# Agentic CI

Set a repository up so parallel agents and humans iterate fast and land small
changes often, while the suite and gate, not a reviewer's click, prove each
landing safe. The posture is platform-agnostic: state every invariant in terms
of the project's own OS, shell, task runner, language and package manager.
Names such as `land`, `gate` or `watch-main` are roles, not required file
names. Concrete tools below are examples only.

**Use for:** adopting or auditing this posture in a repository, designing its
landing/gate/test-runner/caching/staging tooling, or deciding which parts fit
a production-sensitive project.

**Not for:** one slow or duplicated hosted pipeline, check placement or reuse
of a green run (`/th-engineering` ci-discipline); writing or condensing tests
in a repository whose tooling already exists (`/th-engineering` test-rigor);
PR-based Beads delivery (`../beads-sprint/`); where doctrine and standards
live (`../project-shape/`).

## Applicability: is the project production-sensitive?

Decide this first and record it with the adoption plan. It changes where
direct landing points, never the testing discipline.

| Project | Direct landing target | Promotion to protected `main` / production |
|---|---|---|
| **Not production-sensitive** (tools, libraries, research, internal or pre-launch systems whose `main` deploys nothing users depend on) | `main` | The landing command is the only route; no PRs, merge queue or duplicating hosted CI |
| **Production-sensitive** (`main` deploys, or regulated, customer-data or availability-critical systems) | Feature or integration branches | Keep the repository's PR, human-review, protected-branch and release gates; the landed branch tip must still pass the same gate |

The hermetic gate, suite integrity, anti-bloat curation, sound caching, local
staging, compatibility baselines and reproducible packaging apply in full to
both. Do not remove an existing protected-branch rule, required check or
human approval to adopt this posture; that change needs explicit owner
authority. When unsure, treat the project as production-sensitive.

## Operating model

1. **The suite is the merge authority.** Every delivered requirement is pinned
   by tests. A red landing branch, a flaky test or an escaped bug is the
   highest-priority defect.
2. **One gate, one landing route.** One local gate decides mergeability; one
   landing command is the only development route to the landing branch. The
   landing agent decides readiness and owns backward compatibility (expand,
   migrate, contract for external contracts; delete obsolete internal paths
   now), risk-matched adversarial review and freshness (rebase on the latest
   landing branch before starting and before landing).
3. **Velocity with integrity.** Skipping, muting, quarantining, retrying until
   green or weakening an assertion to pass is forbidden.
4. **Design for targeted, cached tests and local staging.** Boundaries keep
   each test's inputs small and each component runnable, swappable and
   resettable on its own.

**Adversarial review rounds.** 0 to N rounds by a fresh-context reviewer
trying to break the change, focused on what the suite would miss: missing
scenarios, surviving mutations, unobserved outputs. A round is clean when it
finds no defects, or only missing tests shown to fail on the broken
behavior. After 4 unclean rounds stop, then split or rethink. High-risk
changes need at least one round: commit, state or identity invariants,
retained formats, public contracts, gate/runner/landing tooling, deleting or
weakening tests, environment reset. Trivial changes need none.

## Authority

- Adopting the posture changes how a team lands work. Present the adoption
  plan and production-sensitivity verdict for owner approval before tooling
  changes. Doctrine and standards text follows
  [project-shape](../project-shape/SKILL.md) ownership rules.
- Destructive actions, production deployments, production data resets and
  removal of server-side branch protection always remain explicitly
  human-authorized.
- Local landing defends against accident, not deliberate tampering. Say so in
  the landing policy; the independent watcher is the second look until
  server-side enforcement exists.

## Workflow

1. **Audit.** Inventory languages, build system, package managers, test
   frameworks, supported operating systems and filesystems, git setup, hosted
   CI and branch protection. Record the production-sensitivity verdict.
2. **Map.** Map every posture component onto idiomatic equivalents for this
   stack and platform set. Flag constraints: offline registries, missing
   deterministic seams, file-locking or isolation gaps on a target OS,
   server-side protection.
3. **Document first.** Write concise present-tense doctrine and executable
   specs for the landing, gate and test-runner tooling so humans and agents
   share one contract.
4. **Build in vertical slices.** Runner and gate, then landing, then watcher;
   then affected tests, dependency cache, isolated test reuse, staging and
   packaging. Test the tooling against tiny synthetic git repositories with
   no wall-clock assertions.

Load [the adoption playbook](references/adoption-playbook.md) for the audit
checklist, mapping table, document placement and slice acceptance.

## Reference index

| Read when | Reference |
|---|---|
| Running any adoption phase | [adoption-playbook.md](references/adoption-playbook.md) |
| Building or reviewing the landing command or the gate | [landing-and-gate.md](references/landing-and-gate.md) |
| Building the test runner, guards, affected tests or caches | [testing-and-caching.md](references/testing-and-caching.md) |
| Building the watcher, red-branch protocol, staging, compatibility or packaging | [post-landing-and-delivery.md](references/post-landing-and-delivery.md) |

Every requirement in these references is an invariant to preserve; the
mechanism is the adopter's choice. If a platform cannot provide one
(for example, no reliable file lock), stop and record the gap with the
owner rather than weakening it silently.
