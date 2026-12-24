# External Agents

Letting browser agents and assistants outside the app use it.

**Maintenance contract.** This file records a moving standard. Recheck the
WebMCP sections before relying on them if the date below is over a month old.
Whoever finds a changed fact updates the row and its date in the same change.
Drop disproved rows one revision later.

Last checked: 2026-12-24.

## Decide first

| Audience | Do |
|---|---|
| Only the app's own assistant | Skip WebMCP. It calls the registry directly |
| People using a browser agent on the site | Semantic HTML now. WebMCP adapter if they use Chrome and the tasks matter |
| Other software or agents without a browser | A documented API or an MCP server, with its own authorization |

Don't build the in-app assistant on WebMCP. It would work only where the
browser supports it.

## Baseline for every agent

This is mostly the [accessibility](../../accessibility/SKILL.md) floor. Agents
read some mix of screenshots, HTML and the accessibility tree, so all three
have to agree:

- Real `<button>`, `<a>` and form elements, with a `<label>` tied to each input
- Names that make sense alone: “Archive invoice 1042”, not “Archive” twelve
  times
- The same control in the same place across pages, and no transparent layers
  covering it
- State exposed in markup: selected, expanded, disabled, busy, invalid
- Confirmation for sensitive actions in the page itself, whoever is clicking

`llms.txt` can help agents read documentation. It doesn't make an app operable.

## WebMCP

A proposed API for a page to register tools that a browser's agent can call.

| Fact | Status | Source |
|---|---|---|
| Standing | Community Group draft, not on the W3C Standards Track | [Draft dated 2026-12-24](https://webmachinelearning.github.io/webmcp/) |
| Chrome | Origin trial from Chrome 149. The docs give no end version, and blogs disagree on one | [Chrome docs](https://developer.chrome.com/docs/ai/webmcp) |
| Other engines | WebKit reported opposed, Mozilla neutral. Secondhand, not confirmed | [aiarch.dev](https://aiarch.dev/webmcp) |
| Page scripts can list and run tools | Yes in Chrome's docs, through `getTools()` and `executeTool()` | [Imperative API](https://developer.chrome.com/docs/ai/webmcp/imperative-api) |

Chrome's docs and the draft don't match. Build against what the target browser
ships, and expect it to change:

| Concept | Chrome docs | Draft |
|---|---|---|
| Entry point | `document.modelContext` | `window.toolManager` |
| Description and schema | Top level of the tool | Under `naturalLanguageProperties` |
| Output schema | Optional, from Chrome 159 | Required in `naturalLanguageProperties` |
| Effect `read` | `readOnlyHint: true` | `effectHint: "none"` |
| Effect `write` | No hint | `effectHint: "modifies"` |
| Effect `consequential` | `consequentialHint: true` | `effectHint: "consequential"` |
| Output holds other people's text | `untrustedContentHint: true` | `outputTrustHint: "untrusted"` |
| Share with another origin | `exposedTo` | `exposedToOrigins` |
| List tools | `getTools()` | `new ToolSource(window).tools` |

`view` actions change what's on screen but not data. Neither vocabulary has a
word for that, so describe the navigation in the tool's description and leave
off the read-only hint.

Older guides use `navigator.modelContext`. Chrome's current docs no longer show
it, and [one tracker](https://mcpplaygroundonline.com/blog/what-is-webmcp) covers
the move.

### Adapter rules

- One file maps registry entries to the browser API, behind feature detection.
  Nothing else in the app names WebMCP.
- Calls go through the same dispatcher. The app shows its own confirmation. The
  browser's prompt, driven by a hint, is a courtesy and not the control.
- Treat arguments as untrusted. The calling agent may be acting on another
  site's instructions.
- Register at app level by default. Register the whole set or none of it.
- Share tools with no other origin unless you'd hand that origin the data.
- Keep within Chrome's suggested sizes, which it says may change: 30 characters
  per name, 500 per description, 150 per parameter, 1,500 per result.
- For a plain form, Chrome's declarative attributes (`toolname`,
  `tooldescription`) may be enough. Leave `toolautosubmit` off unless the form
  only reads.

### Sources

- [Best practices](https://developer.chrome.com/docs/ai/webmcp/best-practices),
  [secure tools](https://developer.chrome.com/docs/ai/webmcp/secure-tools) and
  [declarative API](https://developer.chrome.com/docs/ai/webmcp/declarative-api)
- [Agent-friendly sites](https://web.dev/articles/ai-agent-site-ux), web.dev
