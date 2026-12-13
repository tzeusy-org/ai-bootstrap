# Native scene fields

For a custom drawing start with a [generated example](../tests/output/skill-workflow.excalidraw)
or a native file from the editor. Preserve unfamiliar fields on existing
elements. Keep `type: "excalidraw"`, `version: 2`, `source`, `elements`,
`appState` and `files` together.

## Theme and direction

- `appState.viewBackgroundColor` holds the canvas color.
  `excalidrawDiagramTheme` records the source palette for a later export.
  `excalidrawDiagramMode` describes that palette. Applying an extra dark
  filter can invert authored colors.
- `excalidrawDiagramDirection` records TD, TB, LR, RL or BT for reverse
  export. Other editors may discard these extra fields on save.
- Binary assets live in `files`, keyed by the image element's `fileId`.
  An image file alone cannot provide editable internal nodes.

## Editing

Use unique stable element IDs. Retain `groupIds`, bindings, indexes,
version fields and the relative point origin on updates. A text label
references its container through `containerId`. A connector references
its endpoints through `startBinding.elementId` and `endBinding.elementId`.
The target's `boundElements` also lists each child. Verify the relationship
in both directions, then drag a node in the editor.

Use readable `originalText` and `text`. Wrapping may add newlines in
`text`. Use the editor to remeasure after changing a label. Exclude
deleted elements from the live graph.
