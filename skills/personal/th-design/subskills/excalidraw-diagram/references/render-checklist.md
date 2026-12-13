# Check the delivered diagram

1. Run `uv run scripts/render_excalidraw.py flow.excalidraw --check`.
   Inspect missing references, including a label or arrow whose target
   lacks the reciprocal binding. Fix broken links at their source.
2. Render and look at the result at its intended size. Check that the
   first and last nodes, each branch label, group boundary and return
   path are clear. Compare with the source. Inspect clipping, crossings,
   color contrast and alignment. A clean structural check cannot see these.
3. For boxed text target at most 75% width and 65% height with at least
   24 px horizontal and 14 px vertical padding on each side. Add a line
   break or space first. Preserve user-supplied wording. Arrow labels
   sit on a path and have no such box.
4. For a static site, open the actual frame, zoom, enter Edit, change a
   bound label, download and reopen the result. For viz, check the written
   file and reload. Verify the original source remains intact.
5. Keep the native source beside the render. State the authoritative file,
   commands, visible outcome and any omissions. A warning on an intentional
   layout needs visual review before acceptance.

The check returns nonzero for structural and fit findings. A normal export
reports fit warnings and can still produce a preview for diagnosis.

## Implementation

[File checks and writes](../scripts/diagram_io.py) are shared across the
commands. The [isolated browser](../scripts/diagram_browser.py) loads
the sibling viz bundles, allowing only local fonts. The
[HTML packager](../scripts/diagram_html.py) fills the
[editor template](../assets/editor.html). Use the package README for
maintenance and fixture regeneration.
