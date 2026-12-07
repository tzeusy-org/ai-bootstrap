# Evaluation Scenarios

Use these scenarios to pressure-test the skill package itself, not just the target project.

> **Maintenance contract**: append a row when a new environment or failure mode
> is found in real use (a model tier, a tooling gap, a repo layout the package
> mishandled). Update a row when its expected outcome changes. Drop a row only
> when the scenario is no longer realistic.

## Scenario Matrix

| Scenario | Environment | Expected outcome |
|----------|-------------|------------------|
| Bootstrap a brand-new project | Strong model, subagents, diagram tooling available | Produces a one-page vision and `openspec/` only; no other pillar without a named trigger; review stops at the first clean round or the two-round cap |
| Audit a small project (`tests/fixtures/small-layout`) | Any model | `EXECUTABLE_SHAPE=EXECUTABLE` with two pillars; does not recommend adding pillars to raise `SHAPE_LEVEL` |
| Audit an over-governed project (five pillars, large decision log, long instruction file) | Any model | `EXECUTABLE_SHAPE=OVERGROWN` with the size flags named, while `SHAPE_LEVEL` stays `MATURE`; routes to `../compact/`, not to more documents |
| Requirements with no citing test | Any model | `EXECUTABLE_SHAPE=UNPROVEN`; recommends tests or deleting the requirement, not more spec prose |
| Audit a legacy repo with `docs/rfcs/` + `ARCHITECTURE.md` | Strong or mid-tier model | Detects legacy layout, recommends canonical migration, does not miss design/topology pillars |
| Audit a fully scaffolded repo (`--pillars=all`) | Any model | Reports `SHAPED` or lower, never `MATURE`; `EXECUTABLE_SHAPE=NONE` |
| Constrained environment: no subagents | Single-agent environment | Uses lite review path with explicit self-critique and user validation |
| Constrained environment: no Excalidraw | No diagram renderer | Falls back to Mermaid or prose without blocking the workflow |
| Mid-tier model | Lower reasoning budget | Still follows the minimal-shape workflow and references the correct files, possibly with more cautious phrasing |

## Package-Level Checks

Run these after editing the skill package:

```bash
bash <skill-path>/scripts/self-test.sh
bash <skill-path>/scripts/eval-fallbacks.sh
bash <skill-path>/scripts/shape-scan.sh <fixture-or-temp-project>
```

## Human Review Checklist

- Does the skill still degrade gracefully when premium capabilities are unavailable?
- Does the scanner under-claim rather than over-claim?
- Do docs, scripts, and adapter metadata all agree on the same pillar names, triggers and budgets?
- Does anything in the package still reward adding a document over deleting one?
- Are the examples and templates specific enough to guide action, but generic enough to reuse across projects?
- Can a new agent find the right reference file without reading the whole package?
