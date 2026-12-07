# Diagram Regeneration Specs

Load only when regenerating a shape-model diagram (source `.excalidraw` lost,
model changed, or new rendering requested). Each spec feeds `/th-engineering`
(excalidraw-diagram); render SVG next to the source in `assets/`.

## [DIAGRAM: idea-funnel] → `assets/idea-funnel.svg`

Style: conceptual, simple.
Layout: vertical funnel/timeline — wide at top, narrowing toward bottom.
Elements:

- Top: large cloud shape labeled "Idea / Insight" (abstract, fuzzy)
- 5 stages descending vertically, each with:
  - A gate question (free-floating italic text to the right): "Does this align with doctrine?", "Where does this live?", "How would this work?", "What exactly must be built?", "How must this be executed well?", "Plan the work"
  - The pillar that answers it (colored node matching the pillar's color): heart-and-soul, lay-and-land, legends-and-lore, openspec, craft-and-care, task planning
- Arrows between each stage, narrowing (funnel visual)
- Left side: a "reject" arrow branching off after the first gate, labeled "doctrine misalignment — idea dies early"
- Bottom: small precise rectangle labeled "Implementation tasks" (concrete, sharp)

Argument: Ideas enter fuzzy and exit precise. Each pillar sharpens them. Bad ideas are killed early by doctrine.
