# Mermaid interoperability

## Import

Pass the path directly to the command. The conversion runs locally.
Diagnostics may quote input or labels. For confidential sources, redirect
stderr to a private log outside the site and keep previews local too.

```bash
uv run scripts/mermaid_to_excalidraw.py workflow.mmd --svg --html
uv run scripts/mermaid_to_excalidraw.py overview.md --block 2 -o flow.excalidraw
printf 'flowchart LR\n A --> B\n' | uv run scripts/mermaid_to_excalidraw.py - -o flow.excalidraw
```

Input can be raw Mermaid or a top-level fenced `mermaid` block. With
multiple blocks, select one by its one-based position. Stdin requires
`-o`. The output stem sets the sibling filenames. Use `--title` with
`--html` for a readable page title. A syntax error, an image-only result
or a conflicting existing file stops the build before writing.

Flowcharts are the strongest route for editable nodes and bound arrows.
The pinned [Mermaid importer](https://plus.excalidraw.com/docs/mermaid-to-excalidraw/api)
also produces native elements for examples such as sequences, states and
classes. Support depends on the installed build and exact syntax. A pie chart
that imports only as an image belongs in a Mermaid block. For other
unsupported input, explain the limit and propose a faithful representation
before changing diagram families. If the importer reports duplicate IDs,
rename the conflicting node or subgraph. It reserves names such as
`team__title` for the heading of subgraph `team`.

Inspect subgraph boundaries, unusual markers, repeated labels, long lines
and return paths. Layout, typography, icon tokens, styles, links and some
specialized shapes can change or disappear. Keep the original source if
any of them matter. Import does not carry over click actions.

## Export

```bash
uv run scripts/excalidraw_to_mermaid.py edited.excalidraw -o edited-flow.mmd
```

The exporter reads labels attached to rectangles, diamonds and ellipses.
It emits a Mermaid flowchart using the stored direction, defaulting to TD.
Live endpoint bindings determine each relationship. Branch labels, repeated
edges, loops, plain links, arrow directions and dotted links survive.
Unbound or unsupported edges produce warnings. Check the source and rebind
an intended link in the editor before trying again.

Standalone headers become comments and other notes become separate nodes.
Subgraphs flatten. Positions, native groups, freehand marks and images do
not round-trip. A sequence drawing cannot recover its original sequence
syntax through a flowchart exporter. A freehand-only board has no labeled
nodes and fails export. Transcribe verified relationships into a separate
draft for confirmation. Keep one authoritative source.

## Reproducibility

The CLI and viz share the [layout and normalization code](../../viz/assets/web/scene.js).
It preserves named flow nodes, separates parallel edges and normalizes
generated IDs, groups, bindings, seeds and time fields. Viz uses its own
page colors. The CLI applies the chosen theme. Compare bytes with the same
input, flags, runtime, fonts and browser. Font fallback and layout can differ
between platforms. Editing a diagram creates a new source.
