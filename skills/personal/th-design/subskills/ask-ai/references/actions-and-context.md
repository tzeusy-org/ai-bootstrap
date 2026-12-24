# Actions and Context

How the assistant reaches the app: the registry, the tools built from it and
the page context sent with each message.

## Registry entry

| Field | Rule |
|---|---|
| `id` | Stable, verb first: `invoice.archive`. Never shown to users |
| `label` | The text the palette, menu and activity row share |
| `description` | For the model: what it does and when to use it. State what it does, not what it doesn't |
| `input` | Typed schema. Prefer enums and record IDs over free text |
| `effect` | `read`, `view`, `write` or `consequential`. See [consent and safety](consent-and-safety.md) |
| `availability` | True, or a reason a person could read |
| `target` | The record and version a change applies to. For a bulk action, the set and a hash of its versions |
| `count` | How many records these arguments change. Default 1 |
| `run` | Calls the same service the button calls |
| `assistant` | True, or an exclusion reason |

Name execution and initiation differently. `invoice.create` creates one.
`invoice.openCreateForm` opens the form. When the user must supply judgment or
many fields, open the form prefilled and let them submit.

Exclude confirmation buttons, sign-in, credential entry and permission grants.
The assistant can open those pages. The person completes them.

## Dispatcher

All callers share it, so the checks can't be skipped by adding a new surface.
The sketch below covers assistant calls. Clicks from menus go through the same
validation, but the click itself is the consent for a reversible action.

```ts
type Effect = "read" | "view" | "write" | "consequential";
type Failure = "unknown_action" | "invalid_args" | "unavailable" | "declined" | "stale";
type Target = { id: string; version: string };
type Outcome =
  | { ok: true; summary: string; url?: string; undoId?: string; untrusted?: boolean }
  | { ok: false; code: Failure; message: string };

interface Action<State, Args = unknown> {
  id: string;
  label: string;
  description: string;
  effect: Effect;
  input: object; // JSON Schema shown to the model
  parse(raw: unknown): Args; // throws with a message the model can act on
  availability(state: State): true | string;
  target?(args: Args, state: State): Target;
  count?(args: Args): number; // records changed, default 1
  run(args: Args, target: Target | undefined, signal: AbortSignal): Promise<Outcome>;
  assistant: true | { excluded: string };
}

interface Session<State> {
  read(): State;
  sawUntrusted: boolean; // other people's content is in the conversation. Saved with it
  changed: number; // records changed since the user's last message
  // Resolves true only when the user activates a button the app renders.
  confirm(request: { label: string; args: unknown; target?: Target }): Promise<boolean>;
}

const BULK_LIMIT = 5; // tune per app

const fail = (code: Failure, message: string): Outcome => ({ ok: false, code, message });

export async function dispatch<State>(
  actions: Map<string, Action<State, any>>,
  call: { id: string; args: unknown },
  session: Session<State>,
  signal: AbortSignal,
): Promise<Outcome> {
  const action = actions.get(call.id);
  if (!action || action.assistant !== true) {
    return fail("unknown_action", `No action named ${call.id}.`);
  }

  let args: unknown;
  try {
    args = action.parse(call.args);
  } catch (error) {
    return fail("invalid_args", error instanceof Error ? error.message : String(error));
  }

  const before = session.read();
  const available = action.availability(before);
  if (available !== true) return fail("unavailable", available);
  const target = action.target?.(args, before);

  const changes = action.effect === "write" || action.effect === "consequential";
  const count = changes ? (action.count?.(args) ?? 1) : 0;
  const mustConfirm =
    action.effect === "consequential" ||
    (action.effect === "write" &&
      (session.sawUntrusted || session.changed + count > BULK_LIMIT));
  if (mustConfirm) {
    if (!(await session.confirm({ label: action.label, args, target }))) {
      return fail("declined", "The user declined. Don't retry unless they ask.");
    }
    const after = session.read();
    const stillAvailable = action.availability(after);
    if (stillAvailable !== true) return fail("unavailable", stillAvailable);
    const now = action.target?.(args, after);
    if (now?.id !== target?.id || now?.version !== target?.version) {
      return fail("stale", "The record changed after it was shown. Read it again.");
    }
  }

  signal.throwIfAborted();
  const outcome = await action.run(args, target, signal);
  if (outcome.ok) {
    session.changed += count;
    if (outcome.untrusted) session.sawUntrusted = true;
  }
  return outcome;
}
```

The browser check gives good feedback. The server is the control: `run` sends
the target version as a precondition and an idempotency key, and the API
authorizes the call as this user. Server-side reads that return other people's
content must set `sawUntrusted` too.

`changed` counts across calls, so forty single archives hit the same gate as one
bulk archive. Offer a bulk action wherever people work on lists, so that gate is
one card instead of a card per record. Run changes one at a time. Parallel calls
would each read the count before the others raise it.

## Tools the model sees

Start with a small core:

| Tool | Purpose |
|---|---|
| `search` | Find pages, records, help and actions. Returns IDs, types and URLs |
| `navigate` | Go to a registered route by ID and typed params, never a raw URL |
| `highlight` | Scroll to and outline a registered control or record |
| `get_page_state` | Read the current route, selection and visible record IDs again |

Then expose the registry's actions:

- **Few actions:** one tool each, so every schema is in view.
- **Many actions:** let the model look them up. `search` returns an action's
  description and schema, and `run_action` dispatches it. Some providers offer
  tool search that does this natively. There is no agreed cutoff. Switch when
  the task set shows wrong picks, slow replies or high cost.
- **Overlap hurts more than count.** Merge tools a person would struggle to
  tell apart.

Keep the tool list and its order fixed for the whole conversation. When an
action doesn't apply, return `unavailable` with the reason. Swapping tools by
page confuses the history and, with prefix-based prompt caching, discards the
cache.

## Actions must outlive their page

A tool registered inside a page component disappears when that page unmounts, so
the assistant can't act on anything the user isn't already looking at. Register
actions at the app level and call shared services. If an action truly needs a
page, the dispatcher navigates there, waits until the page reports ready, then
runs it.

## Results

- Resolve after the app state has changed, so the next step doesn't read the
  old page.
- Return the outcome, the record's URL and an undo ID where one exists. Trim
  records to the fields that help choose the next step, and page long lists.
- Make errors say what to change: “`status` must be one of draft, sent, paid”.
  Report a failure as a failure, or the model will describe it as success.
- Accept what people type. Parse “next Friday” in code instead of asking the
  model to do date arithmetic.

## Page context

Send with each message: route ID and params, selected record IDs, active
filters, visible record IDs and types, and whether a form has unsaved changes.
Leave out raw DOM, hidden fields, credentials and records the user can't open.

- Attach it to the newest message, not the system prompt. It describes the
  moment the user pressed send, and stable prefixes stay cacheable.
- Treat it as a hint from the browser. Identity, tenant and role come from the
  server session.
- Names and titles that other people wrote are untrusted content. Send IDs and
  fetch names through a tool that marks them.
- After navigation or a change, the model calls `get_page_state` instead of
  relying on the original snapshot.
- Removing the context chip means it: the message carries no page context, and
  `get_page_state` returns nothing until the user adds it back or asks the
  assistant to look.
- “This”, “these” and “here” resolve against the selection, then the open
  record. If neither settles it, ask.

## Where things run

- The browser runs navigation, highlighting and anything about local UI state.
- The server runs the model call, data search and changes, using the user's
  session. Model keys never reach the browser.
- A conversation is bound to the tab that started the run. If that tab closes,
  a pending browser tool fails cleanly instead of running in another tab.

## Sources

Checked 2026-12-24. The registry, dispatcher and route rules are this skill's
synthesis. These sources support the parts:

- [AG-UI tools](https://docs.ag-ui.com/concepts/tools.md): tools defined and run
  by the frontend, and errors reported as errors
- CopilotKit [frontend tools](https://docs.copilotkit.ai/frontend-tools) and
  [read-only context](https://docs.copilotkit.ai/shared-state/agent-readonly):
  context is untrusted, access facts come from the server
- [Chrome's WebMCP practices](https://developer.chrome.com/docs/ai/webmcp/best-practices):
  one shared service, no overlapping tools, stale-state checks, resolving after
  the UI updates
