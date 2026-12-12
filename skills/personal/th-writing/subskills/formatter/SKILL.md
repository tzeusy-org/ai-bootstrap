---
name: formatter
description: >
  Use for requested mechanical blog edits, including "format this post",
  "fix the frontmatter" and "make this MDX build".
metadata:
  owner: tze
  authors: [tze, OpenAI Codex]
  status: active
  last_reviewed: "2026-12-12"
---

# Format a post

Apply the [post checks](../../references/publishing.md) before editing.
For review-only requests report findings without writes. During formatting
preserve voice, meaning, existing unrelated edits and all content. Flag
subjective decisions for the [editor](../editor/SKILL.md). Never insert
placeholders, draft scaffolding or a checklist in publishable text.

## Mechanical repairs

- Preserve the project's field names, date semantics and YAML types. Repair
  unambiguous indentation, quoting and list syntax. Never invent metadata.
- Use the actual parser and site conventions. Distinguish MDX expressions,
  JSX, escaped text, code spans and fenced examples from prose. Escape
  literal angle brackets or braces only where the dialect requires it.
  Preserve intentional markup. Repair unambiguous fence, table, emphasis
  and details-tag errors. Report uncertain structure and missing URLs.
- Respect the site's image paths. A generic filename alone is insufficient
  reason to move an asset. For requested renames, establish bundle ownership,
  check inbound references across the site including frontmatter and builds,
  and record the old and new paths before moving. Keep shared, linked or
  dynamically referenced assets in place when ownership or reach is unclear.
- Derive readable names from existing descriptions. Check for aliases,
  case collisions and occupied destinations including dangling symlinks.
  Use a no-clobber operation and verify it succeeded before updating every
  reference. If a move or verification fails, undo only your own changes
  without overwriting subsequent edits. Report any unresolved state.

## Verify

Reparse the changed files and run the project's focused parser, render or
build check when available. Inspect the diff for content loss and repeated
edits, resolve updated references and check for broken links. Report paths,
mechanical changes, verification evidence and remaining blockers per post.
When a check is unavailable mark it unverified. A source scan alone cannot
establish build success.
