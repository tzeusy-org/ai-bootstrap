# Legends and Lore — Design Contracts Layer Guide

## Purpose

The design contracts layer answers **HOW**: how the system works at the wire/protocol/API level. These are the authoritative technical contracts that code must conform to — protobuf schemas, state machines, field allocations, latency budgets, and integration contracts.

**Write an RFC only for a decision that is hard to reverse or that crosses components.** Everything else is decided in the change that needs it. (A parked-idea stub written by the feature-request funnel is a live decision record, not an RFC.) The pillar exists once the first such decision does; its `README.md` records that decision on a `Trigger:` line.

## Recommended Structure

```
about/legends-and-lore/
├── README.md                # Trigger line, index of live contracts
├── rfcs/                    # Numbered design documents
│   ├── 0001-<name>.md       # Each RFC records one hard-to-reverse or cross-component decision
│   └── ...
└── ideas-ledger.md          # Optional: open items only (parked ideas, pending owner calls)
```

## RFC Format

Each RFC should follow a consistent structure:

```markdown
# RFC NNNN: <Title>

**Status:** Draft | Review | Accepted | Superseded
**Author:** <name>
**Date:** <YYYY-MM-DD>

## Summary
One paragraph: what this RFC defines and why.

## Motivation
What problem does this solve? Link to doctrine principles.

## Design
The technical contract. Include:
- Data models / protobuf schemas
- State machines with transition rules
- Wire formats and field allocations
- Quantitative budgets (latency, size, capacity)
- Error handling contracts

## Integration
How this subsystem connects to others. Cross-RFC references.

## Alternatives Considered
What was rejected and why. Prevents re-litigation.

## V1 Scope
What ships in v1 vs defers. Must align with doctrine's v1 scope.
```

## Numbering Convention

- 4-digit zero-padded: `0001`, `0002`, etc.
- Numbers are permanent — never reuse a retired number
- Group related RFCs by functional area when possible

## Reviews

Review an RFC with the protocol and stop rule in `review-protocol.md`. Resolve
each must-fix finding into the RFC text; "Alternatives Considered" keeps the
trade-offs worth remembering. Do not keep review-round files or decision
records here: once resolved, they live in git or under `about/archive/`.

## Key Contracts

Identify and highlight load-bearing contracts — decisions that, if violated, break cross-subsystem integration. List these prominently in the local `legends-and-lore` skill so agents see them immediately.

Examples of load-bearing contracts:
- Field number allocations in protobuf envelopes
- State machine transition rules
- Latency budgets on hot paths
- Priority/arbitration stacks

## Maturity Levels

| Level | Signal |
|-------|--------|
| Absent | No design docs beyond inline code comments |
| Nascent | Some design docs exist but unnumbered and unreviewed |
| Structured | Numbered RFCs in `about/legends-and-lore/rfcs/`, some reviews |
| Mature | Each RFC covers a hard-to-reverse or cross-component decision the code still follows; superseded RFCs are deleted |

## Evolution

Design contracts evolve faster than doctrine but slower than code. When an RFC needs updating:
1. Rewrite the RFC in place to state the current contract; when a new RFC supersedes an old one, delete the old one in the same change, or move it to `about/archive/`
2. Update downstream specs to reflect the change
3. Put the motivating doctrine principle or implementation discovery in the commit message
