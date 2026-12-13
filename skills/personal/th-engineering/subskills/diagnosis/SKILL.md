---
name: diagnosis
description: >
  Use to investigate a bug, flaky failure, incident or performance regression
  and assess evidence for a cause or repair.
metadata:
  owner: tze
  authors:
    - OpenAI Codex
    - tze
    - Claude Fable 5
  status: active
  last_reviewed: "2026-12-13"
---

# Diagnosis

Use for “why did this break?”, “it fails one run in twenty” or “p99 doubled”.
For pipeline waits use [ci-discipline](../ci-discipline/SKILL.md).
A diagnosis request ends with evidence and uncertainty.

## Distinguish causes

Preserve the original failure, revision, environment and inputs. Compare
a known good case. Find the cheapest faithful check where plausible
explanations predict different results. Vary one relevant factor and
trace the first departure from the contract.

For example, a timeout after sending leaves receipt unknown. Correlate
attempt IDs with receiver records. Isolate caller retry from redelivery
by disabling one path in a simulation of a lost reply.

- **Live incident.** Start from existing evidence. Use sanitized inputs.
  Limit stress, replay and fault injection to authorized isolated targets
  with bounded load and duration.
- **Flake.** Record failures out of total attempts, seed, timing, order and
  concurrency. Prefer a controlled interleaving. Verify that stress
  reproduces the original failure. Separate ordinary and amplified rates.
- **Performance.** Compare like workloads, cache state, sample sizes and
  distributions against a measured baseline. Report variability.
- **Instrumentation.** If authorized, capture only safe fields that
  distinguish causes. Tag temporary probes and verify removal. Turn
  lasting gaps into deliberate diagnostics.

When reproduction is unsafe or inconclusive, state what the evidence
supports, alternatives still open and the next discriminating check.

## When fixing

Separate mitigation from repair. Use the same failing case before and
after, plus a control that should stay unchanged. Check for displaced
effects or suppressed errors. A green streak alone cannot establish a fix.

Keep a [regression test](../test-rigor/SKILL.md) where the cause is
observable. Force the failing order for a race when possible. Repeat the
same measurement for performance claims. Identify how to prevent recurrence
and apply the [definition of done](../engineering-bar/SKILL.md#definition-of-done).
