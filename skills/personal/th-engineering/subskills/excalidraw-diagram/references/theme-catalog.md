# Theme Catalog

Themes live in `references/themes/catalog.json` and individual JSON theme files in `references/themes/`.

## How to Use

1. Pick a theme name from the catalog. If the user requests none, use `default`.
2. Read the matching theme file before generating diagram colors.
3. Set `appState.excalidrawDiagramTheme` to the selected theme name in the `.excalidraw` file.
4. Set `appState.viewBackgroundColor` to the theme's `background`.

## Theme Shape

Each theme file declares:

- `name`
- `mode`
- `background`
- `fills`
- `strokes`
- `text`
- `evidence`

Mode is implicit in the theme. Do not add a separate dark-mode switch.

## Available themes

Use [the catalog](themes/catalog.json) for the available names, filenames
and default. All colors must come from the selected theme file.
