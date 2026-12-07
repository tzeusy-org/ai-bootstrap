---
name: viz
description: >
  Use to show something to the owner as a local web page instead of chat
  text: an explanation, plan, architecture, comparison, or report rendered by
  a fixed, pre-designed site served on 0.0.0.0, with Mermaid diagrams and
  Excalidraw diagrams the reader can edit in the page. Works from any agent
  harness: the agent writes one Markdown file and runs a script; it never
  designs or styles the site.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5.2
  status: active
  last_reviewed: "2026-12-08"
compatibility: Needs uv and Python 3.11+ (stdlib only) and a free TCP port. The served site is fully vendored and loads nothing from the network. Rebuilding the vendored bundles needs node and npm.
---

# Viz

Local artifact pages. A page is one Markdown file; the site around it
(layout, type, colour, diagram rendering, the diagram editor, live reload) is
a fixed template in this package. That split is the point: every page costs
the tokens of its content and nothing else, and every page looks like the
same product.

## Use This Skill When

- An answer is better looked at than read: a system, a flow, a sequence, a
  plan with structure, a comparison, a set of numbers
- The owner asks to see something as a page, or will open it from another
  device
- A diagram should be the owner's to rearrange and annotate, with the result
  readable by the agent afterwards

Sample phrasings: "show me this as a page", "put that on a page I can open",
"visualize this architecture", "draw this so I can edit it", "make me a
dashboard of these results", "give me a link".

## Do Not Use This Skill For

- A product UI, a site with its own design, or anything the fixed template
  should not dictate: [frontend-design](../frontend-design/SKILL.md)
- A figure that ships inside a blog post: `/th-writing` (visual-explainer)
- A one-line answer, or content with no structure to show
- Changing how pages look. That is maintenance of this package (below), done
  once for every page, never per page

## Workflow

Everything runs through [scripts/viz.py](scripts/viz.py). Resolve its path
from the path of this file; never assume the working directory.

```bash
VIZ="<this-package>/scripts/viz.py"
uv run "$VIZ" new <slug> --title "<title>" --summary "<one line>"   # prints VIZ_PAGE=<path to page.md>
# write the page: edit that file, add any files it references beside it
uv run "$VIZ" check <slug>     # one line per problem, then VIZ_CHECK=ok|fail
uv run "$VIZ" serve <slug>     # starts or reuses the server; last line is VIZ_URL=<link>
```

1. **Scaffold** with `new`, which copies
   [assets/page-template.md](assets/page-template.md). Slugs are lowercase
   words and hyphens. Pages live in `~/.tmp/viz/<slug>/` unless `--root` or
   `$VIZ_ROOT` says otherwise.
2. **Write the page** in Markdown using the blocks in
   [references/blocks.md](references/blocks.md) (load it once per session; it
   is the whole authoring surface). Lead with a diagram, then the detail.
3. **Check** until `VIZ_CHECK=ok`. It validates block syntax, file
   references, and scene files without a browser, and warns when a long page
   has no visual.
4. **Serve** and give the owner the `VIZ_URL=` line. One server covers every
   page; re-running `serve` is free and returns the same link.
5. **Revise by editing the file.** An open page reloads itself on every
   change; do not re-run anything.
6. **Read back what the owner did.** `uv run "$VIZ" status <slug>` reports
   what their browser saw: figure count and any diagram that failed to draw,
   with Mermaid's own error text. Fix those without asking. An `excalidraw`
   block's `.excalidraw` file holds whatever the owner drew: re-read it
   before changing it, and treat their edits as input, not as drift to
   overwrite.

Stop the server with `uv run "$VIZ" stop` when the owner is done with it; it
otherwise keeps running across sessions.

## Show, Don't List

A page that is only prose should have been a chat reply. Pick the form from
what the content is:

| Content | Form |
|---|---|
| Steps, decisions, branching | `mermaid` flowchart |
| Who calls whom, in what order | `mermaid` sequenceDiagram |
| Components and their connections | `excalidraw` seeded from a flowchart, or `mermaid` flowchart with subgraphs |
| States and transitions | `mermaid` stateDiagram-v2 |
| Entities and relations | `mermaid` erDiagram |
| Schedule, phases, history | `mermaid` gantt or timeline |
| A few headline numbers | `stats` |
| Options against criteria | table |
| Trend or share from real numbers | `mermaid` xychart-beta or pie |
| A caveat or decision the reader must not miss | callout |
| Something the fixed blocks cannot express | `embed` of a self-contained HTML file |

Choose what to draw with the same test `/th-writing`'s visual-explainer
uses: a figure earns its place when it changes what the reader understands,
and one figure carries one idea. Several small diagrams beat one that shows
everything.

**Mermaid or Excalidraw.** Mermaid when the structure is the message and the
layout can be automatic: it is a few lines to write. Excalidraw when the
owner will want to move, group, or annotate, or when position carries
meaning. Write the Excalidraw block with a Mermaid seed and the page
converts it to an editable scene on first open, so an editable diagram costs
no more tokens than a static one. Hand-author `.excalidraw` JSON only when
the layout must be exact; `/th-engineering`'s excalidraw-diagram subskill
owns that craft.

## Boundaries

- The server binds 0.0.0.0 so the owner can open pages from other devices.
  Every URL carries an unguessable path token, stable across restarts; a
  request without it gets 404. `--no-token` removes that: use it only when
  the owner asks.
- The only thing a browser can write is a scene file named by an
  `excalidraw` block on that page. Nothing else on disk is writable through
  the site.
- Pages are served to whoever holds the link. Keep secrets and credentials
  out of them.
- An `embed` runs in a sandboxed frame with scripts allowed and no access to
  the page around it.

## Maintaining The Template

Look and behaviour live in `assets/web/` (`page.html`, `index.html`,
`page.css`, `page.js`); rendering and the server in `scripts/viz.py`. A change
there is a change to every page: hold it to this superskill's
[design bar](../design-bar/SKILL.md), then run both test tiers.

```bash
uv run <this-package>/tests/test_viz.py
uv run --with pytest --with playwright pytest -q <this-package>/tests/test_page_browser.py
```

The diagram libraries under `assets/vendor/` are built from pinned npm
versions by [scripts/refresh_vendor.sh](scripts/refresh_vendor.sh); run it to
upgrade them, then re-run the tests. A running server restarts itself on the
next `serve` after any change to this package.
