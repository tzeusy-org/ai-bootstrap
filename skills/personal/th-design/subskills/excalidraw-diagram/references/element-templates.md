# Editing native elements

Read just the objects you need. The [example](../tests/output/skill-workflow.excalidraw)
contains a decision, its label, incoming connector and two labeled exits.

```bash
jq '.elements[] | select(.id == "check" or .containerId == "check" or .startBinding.elementId == "check" or .endBinding.elementId == "check")' tests/output/skill-workflow.excalidraw
```

Prefer editing the compact source or using the editor. For a spatial
annotation or correction, these are fragments of an existing scene.

## Box and label

```json
[
  {"type":"rectangle","id":"build","x":40,"y":20,"width":180,"height":72,
   "boundElements":[{"id":"label","type":"text"},{"id":"next","type":"arrow"}]},
  {"type":"text","id":"label","containerId":"build","text":"Build","originalText":"Build",
   "fontFamily":3,"fontSize":18,"textAlign":"center","verticalAlign":"middle"}
]
```

Keep a standalone caption unbound. A label that should travel with its
node or connector needs a binding. For an ellipse or diamond account for
the narrower interior. Measure before resizing.

## Connector

```json
[
  {"type":"arrow","id":"next","x":223,"y":56,"points":[[0,0],[94,0]],
   "startBinding":{"elementId":"build","focus":0,"gap":3},
   "endBinding":{"elementId":"test","focus":0,"gap":3},
   "startArrowhead":null,"endArrowhead":"arrow"},
  {"type":"rectangle","id":"test","x":320,"y":20,"width":180,"height":72,
   "boundElements":[{"id":"next","type":"arrow"}]}
]
```

Points are relative to the connector's own origin. Leave bends clear
of other objects. Prefer separate labeled exits to an ambiguous fork.
Use the palette's structural stroke for guides, and a contrasting
directional stroke for data flow. Use smooth lines (`roughness: 0`) and
full opacity unless the diagram calls for a different treatment.
