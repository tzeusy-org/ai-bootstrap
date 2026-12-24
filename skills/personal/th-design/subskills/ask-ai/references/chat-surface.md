# Chat Surface

How the assistant is opened, how it answers and how it moves the user around.

## Entry

Offer one assistant with two ways in: a visible “Ask AI” button on every page
and a row in the command palette. If support chat already exists, merge the
entry points so users never choose between bots.

Palette behavior:

- Enter runs the highlighted row. While anything matches, that's a match.
- “Ask AI: <their text>” is the last row whenever there's text. Don't move it
  as results change.
- With no matches it's the only row, so Enter asks. Don't highlight it while
  results are still loading, or a fast typist sends a search to the model.
- A modified Enter, such as Ctrl/Cmd+Enter, asks from any state. Show the
  binding in the row.
- Asking opens the panel with the text already sent. The user doesn't retype.

[Discoverability](../../discoverability/SKILL.md) owns the palette and shortcut
conflicts. Ctrl/Cmd+K is often taken by browsers and rich-text editors.

A link may prefill a question (`?ask=`) but must never send it. Otherwise any
website can make a signed-in user's assistant run a prompt.

## Panel

- Dock it beside the page so both stay visible. Let the user resize it. A modal
  hides the thing being discussed.
- Mount it above the router. The conversation, draft and scroll position
  survive navigation and reload.
- On narrow screens it covers the page, so collapse it to a one-line status bar
  when the assistant navigates. The user should see the destination.
- Scope history to the user and tenant. Clear it on account switch. Provide New
  conversation and Delete. A pending confirmation does not survive a reload.
- Say in one line what is sent to the model and how long it is kept, near the
  composer or one click away.

## Opening state

- Show what the assistant is looking at as a removable chip: “Invoice 1042”,
  “3 selected”. People assume a chatbot can't see their page unless told.
- Offer two to four suggestions for this page, as buttons. Build them from
  registry actions that are available now, so each one works.
- No greeting, mascot or “How can I help you today?”. The placeholder names a
  real task: “Ask about invoices, or tell me where to go”.

## Answers

- Put the answer in the first sentence. Add only the caveats needed to make it
  correct, then offer follow-ups as buttons.
- If the assistant can't do it, say so in the first sentence and link the
  nearest page that can.
- Link every record and page it mentions. Take figures from tool results and
  show where they came from.
- Render records with the app's own components (row, card, status) from IDs, so
  they look and behave like the rest of the app.
- Ask at most one clarifying question at a time, with the likely answers as
  buttons.
- If the answer is a view the app already has, open that view filtered instead
  of rebuilding the table in chat.

## Moving the user

| The user said | Do |
|---|---|
| “Take me to…”, “open…”, “show me…” | Navigate now, say where in one line |
| A question whose answer lives on a page | Answer, link it, don't move them |
| “How do I…” | Go to the control if asked, or link to it. Highlight it. Offer to do it |
| A task that spans pages | Prefer actions that don't navigate. End on the page showing the result |

- Each navigation is one ordinary history entry. Back undoes it.
- Unsaved changes trigger the app's usual guard. The assistant can't dismiss it.
- If the user navigates during a run, they win. Later steps don't pull them
  back. Offer a link when done.
- Highlighting scrolls the target into view and outlines it until the next
  interaction. It never clicks. Honor reduced motion.

## While it works

- Acknowledge send at once ([interaction-speed](../../interaction-speed/SKILL.md)
  owns the budgets). Then name the real step: “Searching invoices”.
- Show each action as one line using the registry label, expandable to its
  inputs and result. No tool names, JSON or raw reasoning.
- Changes stay visible after the run, with Undo beside them.
- Keep the composer live so the user can queue a correction.
- Stop is always available. Its result is exact: “Stopped. 3 of 8 archived.”
  with Undo for the three.
- Keep the top of a new answer in view. Don't scroll to follow the text, and
  never move someone who has scrolled up.

## Failure

| Failure | Show |
|---|---|
| Model unavailable | Palette and search work as normal. The ask row says it's unavailable. The draft is kept |
| Connection lost during a reply | Keep the partial text, marked incomplete, with Retry. Check what was committed before offering to rerun a change |
| Too many steps, or going in circles | Stop at a fixed limit, say what was done and what wasn't |
| Conversation too long | Continue from a summary and say so. The summary keeps the untrusted flag, since hostile text can survive it |
| Wrong answer | One-click report that captures the question, actions and page |

## Accessibility of a streaming panel

[Accessibility](../../accessibility/SKILL.md) sets the floor. Chat adds:

- Keep the growing text out of live regions, including a `role="log"`
  transcript, which announces additions. Announce the start, then the finished
  answer once. For a long answer, announce a summary.
- Use one visually hidden status region for “Searching invoices”, “Done” and
  “Waiting for your approval”.
- Keep focus in the composer after sending. When the assistant navigates,
  announce the page and offer a key that moves focus to the new content.
- A confirmation is announced and reachable, but doesn't grab focus while the
  user is typing.
- Label the panel. Give each message a hidden heading naming its speaker, so
  screen reader users can jump between turns.
- Stop, Undo and Copy have names, visible focus and keyboard access.

Test with at least two screen reader and browser pairs. Live regions behave
differently across them.

## Sources

Checked 2026-12-24. Rules without a source here are owner defaults.

- NN/g [site chatbot guidelines](https://www.nngroup.com/articles/ai-chatbots-design-guidelines/):
  one entry point, every page, stated abilities, suggestion buttons, resizing,
  no autoscroll
- NN/g [Less Chat, More Answer](https://www.nngroup.com/articles/less-chat-more-answer/):
  short answers, refusals first, few clarifying questions
- [xCloud's palette](https://xcloud.host/ask-the-xcloud-ai-assistant-from-anywhere-with-cmd-k/index.md)
  and [Raycast Quick AI](https://manual.raycast.com/ai/quick-ai): search first,
  ask as fallback. These are product examples, not research
- Smashing Magazine, [accessible LLM chat](https://smashingmagazine.com/2026/11/making-immersive-llm-chat-experiences-more-accessible/):
  announce on completion, one dedicated live region, focus, headings
