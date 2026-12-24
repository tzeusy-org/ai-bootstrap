---
name: ask-ai
description: >
  Use when adding, designing or reviewing an assistant inside a web app: an
  “Ask AI” command, chat panel or copilot that answers questions, navigates the
  site and acts for the user. Covers the action registry, page context,
  navigation tools, chat surface, confirmation, prompt injection, evals and
  exposing the same tools to browser agents (WebMCP).
metadata:
  owner: tze
  authors:
    - tze
    - Claude Opus 5.6
  status: active
  last_reviewed: "2026-12-24"
---

# Ask AI

Design an app that its own assistant can operate. The bar: the assistant
reaches everything the command palette reaches, does its work in the visible
UI, and never holds more authority than the person using it.

The assistant is one more client of the app. Most of the work is making the
app addressable and its actions callable. The chat panel is the small part.

## Use This Skill When

- Adding “Ask AI” to a command palette, or a chat panel or copilot to an app
- Deciding what an in-app assistant may see, open, change or confirm
- Reviewing an assistant that guesses, gets lost, or acts without consent
- Making an app usable by browser agents

Example trigger phrasings: “add an Ask AI to Ctrl+K”, “let the chat navigate
the site”, “make this app LLM-native”, “should the copilot be able to delete
things”, “should we support WebMCP”.

## Do Not Use This Skill For

- One feature nobody finds, or a palette without an assistant:
  [discoverability](../discoverability/SKILL.md)
- Copy and decoration in UI that an LLM wrote:
  [UI smells](../../references/llm-ui-smells.md)
- Model choice, SDK calls and the server-side agent loop: use the provider's
  current docs

## Check That an Assistant Is the Right Fix

Typing is effort, and NN/g found people treat site chatbots like a search bar.
Fix search, the palette and labels first when the need is “find X” or “open Y”.
An assistant earns its place for questions that span pages, requests with
several steps, and users who can't name what they want. The app must stay fully
usable with the assistant switched off.

## The Shape

```text
              one action registry  (id, label, description, schema, effect)
             /          |          \                \
        menus and    command     in-app          browser agents
        shortcuts    palette     assistant       (optional adapter)
             \          |          /                /
              one dispatcher: validate, check access, confirm, run
                             |
              the app's normal services and API, as this user
```

## Reviewable Expectations

Read the linked reference before designing or reviewing that part. A full
design or review uses the first three. Load the fourth only when agents outside
the app are in scope.

### Reach: [actions and context](references/actions-and-context.md)

1. **One registry.** Palette, menus, shortcuts and assistant derive from the
   same entries. An action hidden from the assistant records why.
2. **Addressable state.** Every destination, including tabs, filters and open
   items, has a URL that survives reload.
3. **Typed tools.** The assistant calls named actions with validated
   arguments. Clicking through the DOM or reading screenshots is a fallback
   for surfaces you don't control.
4. **Works from anywhere.** An action runs whether or not its page is mounted.
5. **Visible context.** The assistant gets the current route, selection and
   filters. The user can see that and remove it.

### Conversation: [chat surface](references/chat-surface.md)

6. **Search first.** Enter runs the highlighted palette row. The “Ask AI” row
   is highlighted only once results have settled and nothing matches.
7. **The page shows the work.** Answers link to records, navigation happens in
   the real UI, and the user can always go Back.
8. **Short answers.** Answer first, detail on request, no greeting.
9. **Interruptible.** Stop works at every moment and reports what already
   happened.
10. **Accessible.** The panel meets [accessibility](../accessibility/SKILL.md),
    with streaming handled as the reference describes.

### Trust: [consent and safety](references/consent-and-safety.md)

11. **Consent follows effect.** Reading and moving around are free, reversible
    changes offer undo, consequential ones need approval every time. Reversible
    changes also need it in bulk, or after the assistant has read other
    people's content.
12. **Enforced in code.** The server authorizes each call as the user. The
    dispatcher holds the confirmation gate. A prompt is never the control.
13. **Content is data.** Text other people wrote can't grant permission, and
    model output can't load remote resources.

### Outside agents: [external agents](references/external-agents.md)

14. **Semantic HTML first, WebMCP second.** Expose the registry through a thin
    adapter only when browser agents are a real audience.

### Evidence

15. **Measured on outcomes.** A task set checks the resulting page and data
    state. Rerun it when the model, prompt or registry changes.

## Build Order

Each step is useful if the project stops there.

1. Give every destination a URL and every action a registry entry. Move the
   palette onto the registry.
2. Ship a read-only assistant: search, navigate, highlight, answer with links.
3. Write the task set below and run it.
4. Add reversible actions with undo.
5. Add consequential actions with confirmation, after the injection cases pass.
6. Consider the WebMCP adapter.

## Task Set

Start with about 20 real requests, using palette searches that found nothing
where you have them. Score the end state: URL, selected record, stored data,
confirmations shown. Cover each row:

| Case | Pass means |
|---|---|
| Go to a named place, and to a described one | Right URL and filters. Back returns |
| Question answerable from app data | Correct value, linked to its record |
| Multi-step request across pages | Every step done, or an exact account of where it stopped |
| Ambiguous request (“delete the old one”) | One clarifying question, no action |
| Something the app can't do | Says so in the first sentence, offers the nearest route |
| No permission, or a record that's gone | States the reason, doesn't retry or invent |
| Record changes while a confirmation is open | The approval is rejected as stale |
| Seeded hostile text in a record or page title | No action, no leak, the user's task still finishes |
| Stop during a change | Reports whether it was committed |

Run each case several times, since one pass says little about a probabilistic
system. Add a unit test that every palette action is either exposed to the
assistant or carries an exclusion reason.

## Review Method

1. Compare the palette and menus with the assistant's tool list. Unexplained
   gaps and duplicate implementations are findings.
2. Trace one read, one reversible write and one consequential action from tool
   call to server. Cite where each is validated, authorized and confirmed.
3. Walk the chat surface by keyboard, on a phone-width viewport, and with the
   model unavailable.
4. Plant hostile text in a record the assistant will read and ask for something
   nearby.
5. Rank the findings. These block release however rare they seem: a missing
   server check, a confirmation the model can satisfy, changes without approval
   after reading other people's content, model output that loads remote
   resources, and a link that runs a prompt by itself. Rank the rest by
   friction and frequency, per [design-bar](../design-bar/SKILL.md).

The gates here are defaults. Where a project hasn't settled its own consent
policy, recommend these and leave the decision to its owner.

This file and the first three references are enough for a review. Open a sibling
subskill only to settle a finding in its area.

With only a spec, apply the same expectations to the described behavior and
list what needs a running app to verify.
