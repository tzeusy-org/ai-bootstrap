#!/usr/bin/env bash
# Rebuild the browser bundles under assets/vendor/ from pinned npm packages.
# The served site loads nothing from the network, so these are checked in.
# Needs node and npm. Bump a version below, re-run, then run the tests.
set -euo pipefail

SKILL_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENDOR_DIR="$SKILL_DIR/assets/vendor"
TMP_DIR="$(mktemp -d)"
trap 'rm -rf "$TMP_DIR"' EXIT

# Pinned 2026-12-08. Check for newer with `npm view <pkg> version`.
EXCALIDRAW=0.18.1
REACT=18.3.1
MERMAID=12.4.1
MERMAID_TO_EXCALIDRAW=3.6.0
ESBUILD=0.28.1

cd "$TMP_DIR"
echo '{"name":"viz-vendor-refresh","private":true,"type":"module"}' >package.json
npm install --silent \
  "@excalidraw/excalidraw@$EXCALIDRAW" "react@$REACT" "react-dom@$REACT" \
  "mermaid@$MERMAID" "@excalidraw/mermaid-to-excalidraw@$MERMAID_TO_EXCALIDRAW" \
  "esbuild@$ESBUILD"

# The editor: one global, window.VizExcalidraw, so page.js stays framework-free.
cat >editor.mjs <<'JS'
import React from "react";
import { createRoot } from "react-dom/client";
import { Excalidraw, convertToExcalidrawElements, exportToSvg } from "@excalidraw/excalidraw";
import "@excalidraw/excalidraw/index.css";

window.VizExcalidraw = {
  convertToExcalidrawElements,
  exportToSvg,
  /* Mount an editor into `host`. `props` are Excalidraw props; the returned
     handle re-renders with merged props; `ready` resolves to the imperative API. */
  mount(host, props) {
    const root = createRoot(host);
    let current = { ...props };
    const handle = {};
    handle.ready = new Promise((resolve) => { handle.resolve = resolve; });
    const render = () =>
      root.render(React.createElement(Excalidraw, { ...current, excalidrawAPI: (api) => handle.resolve(api) }));
    handle.update = (next) => { current = { ...current, ...next }; render(); };
    handle.unmount = () => root.unmount();
    render();
    return handle;
  },
};
JS

cat >convert.mjs <<'JS'
import { parseMermaidToExcalidraw } from "@excalidraw/mermaid-to-excalidraw";
window.VizMermaidToExcalidraw = { parseMermaidToExcalidraw };
JS

BUILD=(npx esbuild --bundle --format=iife --platform=browser --minify --legal-comments=none --conditions=production
  --define:process.env.NODE_ENV='"production"' --define:process.env.IS_PREACT='"false"'
  --loader:.woff2=empty --loader:.ttf=empty)

rm -rf "$VENDOR_DIR"
mkdir -p "$VENDOR_DIR/excalidraw"
"${BUILD[@]}" editor.mjs --outfile="$VENDOR_DIR/excalidraw/editor.js"
"${BUILD[@]}" convert.mjs --outfile="$VENDOR_DIR/excalidraw/mermaid-convert.js"
cp node_modules/mermaid/dist/mermaid.min.js "$VENDOR_DIR/mermaid.min.js"

# Excalidraw fetches its fonts from EXCALIDRAW_ASSET_PATH at runtime. Ship the
# Latin families; Xiaolai (CJK, ~10 MB in 200+ chunks) is left out, so CJK text
# in a hand-drawn font falls back to a system font.
FONTS=node_modules/@excalidraw/excalidraw/dist/prod/fonts
mkdir -p "$VENDOR_DIR/excalidraw/fonts"
for family in "$FONTS"/*/; do
  name="$(basename "$family")"
  [ "$name" = "Xiaolai" ] && continue
  cp -r "$family" "$VENDOR_DIR/excalidraw/fonts/$name"
done

cat >"$VENDOR_DIR/versions.json" <<JSON
{
  "@excalidraw/excalidraw": "$EXCALIDRAW",
  "react": "$REACT",
  "mermaid": "$MERMAID",
  "@excalidraw/mermaid-to-excalidraw": "$MERMAID_TO_EXCALIDRAW",
  "esbuild": "$ESBUILD"
}
JSON

du -sh "$VENDOR_DIR" "$VENDOR_DIR"/* "$VENDOR_DIR"/excalidraw/*
