# Page blocks

Everything a page can contain. A page is `page.md`: frontmatter, then
Markdown, with fenced blocks for visuals. Static guidance; no write-back
needed.

## Frontmatter

```markdown
---
title: Checkout request flow
summary: One line under the title. Inline Markdown allowed.
---
```

`title` is required. Do not repeat it as a `#` heading; sections start at
`##`. `##` and `###` headings build the "On this page" navigation.

## Diagrams

### mermaid

````markdown
```mermaid
%% caption: Happy path and the two failure exits.
flowchart LR
  U[Browser] --> G[API gateway]
  G --> P{Payment ok?}
  P -->|yes| S[(Orders DB)]
  P -->|no| F[Refund queue]
```
````

Any Mermaid diagram type. The optional `%% caption:` line becomes the figure
caption. Colours come from the template in both themes: do not add `style`,
`classDef` colours, or `%%{init}%%` themes. A syntax error shows in the page
and in `viz.py status <slug>`.

### excalidraw

````markdown
```excalidraw
file: architecture.excalidraw
height: 480
caption: Drag to rearrange; edits are saved.
---
flowchart TD
  A[Gateway] --> B[Orders]
  B --> D[(Postgres)]
```
````

An editable diagram. `file` is required: a `.excalidraw` path beside the
page, used by one block only. `height` (pixels, default 480) and `caption`
are optional.

Everything after `---` is a Mermaid seed. When the file does not exist yet,
the first browser to open the page converts the seed into an Excalidraw
scene and saves it to `file`. From then on the file is the diagram and the
seed is ignored: the reader's edits land in the file, and changing the seed
changes nothing. To regenerate, point `file` at a new, unused path such as
`architecture-v2.excalidraw` and keep the old scene intact. Check the new
scene against the reader's changes before considering it complete.
Flowcharts, sequence, class, ER, and state diagrams are good candidates
for native editing. If a seed would produce a single image, the page
reports it and leaves the scene file untouched. A `mermaid` block preserves
the diagram and allows edits to its source. For editable chart values or
slices, choose a chart editor that preserves the data.

Without a seed, the block shows the existing file, or a blank canvas for the
reader to draw on.

## Numbers

````markdown
```stats
99.95% | Availability | last 30 days
182 ms | p95 latency | budget 250 ms
```
````

One tile per line: `value | label | optional note`. Use for two to five
headline figures. Use a table for anything the reader compares row by row;
end a numeric column's rule with a colon (`---:`) to right-align it.

## Embeds

````markdown
```embed
file: simulation.html
height: 420
caption: Drag the slider to change the arrival rate.
```
````

A self-contained `.html` or `.svg` file beside the page, shown in a
sandboxed frame. The escape hatch for an interactive demo the fixed blocks
cannot express. The file brings its own markup and script, loads nothing
from the network, and should follow the page's light and dark themes with
`prefers-color-scheme`.

## Images

`![Alt text](diagram.png "Optional caption")` on its own line becomes a
figure. Paths are relative to the page.

## Text

Standard Markdown: `##` to `####` headings, paragraphs, `**bold**`,
`*italic*`, `` `code` ``, links, nested bullet and numbered lists, task
items (`- [x]`), tables, block quotes, `---` rules, and fenced code with a
language tag. Inline HTML is shown as text; a block that starts with a tag
(for example `<details>`) passes through unchanged up to the next blank
line.

Callouts use the GitHub form, with an optional title after the marker:

```markdown
> [!WARNING] Not idempotent
> Retrying this call charges the card twice.
```

Kinds: `NOTE`, `TIP`, `IMPORTANT`, `WARNING`, `CAUTION`.

Links to another page on the same server are written `../<slug>/`.
