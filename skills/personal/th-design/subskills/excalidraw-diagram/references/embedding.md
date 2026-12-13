# Editable diagrams in HTML

## An existing site or a portable file

```bash
uv run scripts/mermaid_to_excalidraw.py review.mmd -o diagrams/review.excalidraw --html --title "Change review"
# Or start from a native drawing
uv run scripts/render_excalidraw.py architecture.excalidraw -f html -o diagrams/architecture.html --title "System architecture"
```

Copy the generated HTML into the site's static assets. It includes the
scene, editor, styles and bundled fonts. It also opens directly from disk
in current browsers with gzip DecompressionStream support. No runtime server
or external script host is needed. Use a relative URL from the host page.

```html
<figure>
  <iframe src="diagrams/review.html" title="Change review"
    sandbox="allow-scripts allow-downloads" loading="lazy"
    style="display:block;width:100%;height:clamp(30rem,72vh,54rem);border:0">
  </iframe>
  <figcaption>Failed checks return to revision. Download a copy to keep your edits.
    <a href="diagrams/review.html">Open the full editor</a>
  </figcaption>
</figure>
```

Give the surrounding page a concise text equivalent. Load large editors
lazily. Each HTML copy carries several MB of compressed assets. Check site
framing rules and download permissions. Keep the sandbox isolated.
If scripts or downloads are unavailable, provide a native file link and
a static preview, and state the missing capability.

- **Read.** Scroll past a resting diagram. Zoom in or out and drag to pan.
  Fit returns to the whole diagram and releases scrolling.
- **Edit.** Choose Edit, move a node or change a label, then Done.
  Edits stay in the tab. Reloading the original discards them.
- **Keep a copy.** Download the Excalidraw file (Ctrl/Cmd+S) or editable
  HTML. Open the download and verify the changed object and connectors.
  Neither format writes back to a static site.

Treat the published scene, visible text, embedded files and metadata as
public to everyone with access. Check the source for sensitive material
before distributing it. Treat reader-supplied drawings as data.

## A page with file-backed editing

Use [viz](../../viz/SKILL.md) with a declared scene beside `page.md`.
Use its [native block](../../viz/references/blocks.md) for a seed or file.
Avoid putting a second HTML editor inside a viz embed. Verify the file
after an edit and the scene after a reload. Access to the viz server
includes write access to declared scenes.
