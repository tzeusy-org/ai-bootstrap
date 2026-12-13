# Theme catalog

The [catalog](themes/catalog.json) lists names, files and the default.
Use `--theme` to select a palette. The commands read the matching file
and apply it automatically. Mode follows the theme.

- New diagrams default to `default` (dark). Use `vscode-light` for a light
  document. Match the intended reading surface and keep labels legible.
- Existing diagrams retain their canvas and colors unless a new theme
  is requested. Exporting a different theme remaps recognized colors,
  including bound text and arrows. Inspect custom colors separately.
- In a custom scene, record the source `excalidrawDiagramTheme` in
  `appState` and set `viewBackgroundColor` from the same palette.
  The theme file owns fills, strokes, text and evidence colors.
- For a new theme follow the [default palette](themes/default.json).
  Supply both text contrast variants, add the filename to the catalog
  and test direct import and a render from a differently themed source.
