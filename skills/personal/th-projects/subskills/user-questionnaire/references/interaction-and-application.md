# Interaction and Application

Use this reference when the owner starts answering or asks agents to apply the
recorded decisions.

## Asynchronous handoff

At handoff, report the packet path, item count, evidence snapshot, unresolved
unknowns, and validation result. Do not paste the whole packet into chat. The
document must be sufficient for a fresh agent to resume without author-only
context.

## Web form channel

`scripts/questionnaire_web.py serve <packet>` publishes the packet as a local
web form and prints its URL; the owner answers whenever they like. `serve`
publishes only a packet that passes `--require-review-ready` validation;
`render <packet> --out <file>` writes a read-only preview of any packet,
drafts included, flagged as not ready for signoff.

The printed URL is https when the node holds Tailscale HTTPS certificates:
`serve` mounts `/questionnaire-<port>` → `http://127.0.0.1:<port>` with
`tailscale serve --bg`, prints `https://<node>.<tailnet>.ts.net/questionnaire-<port>/q/<token>/`,
and `stop` (or the server's own exit) unmounts it again. A bare `*.ts.net`
name is never printed: the suffix is HSTS-preloaded, so browsers force https
and the plain-HTTP server answers `ERR_SSL_PROTOCOL_ERROR`. Without
certificates, with `--no-tailscale-serve`, or when the mount fails, the URL
uses the node's Tailscale IPv4 (IP literals are exempt from HSTS); off the
tailnet, the FQDN. `--host` or `QUESTIONNAIRE_HOST` prints that host as given
and mounts nothing. Page links are relative so they survive the mount path.
A server killed outright leaves its path mounted; `tailscale serve status`
lists it and `tailscale serve --bg --set-path /questionnaire-<port> off`
removes it.

The page presents the same five elements per item as the chat walkthrough,
keeps every item independent, and asks the apply offer as its own final
control, never inside an item. It is one self-contained file (styles, script,
and diagrams inlined), so it works offline. Layout and behavior:

- an "at a glance" list of every decision with its one-line recommended
  direction and live answer status, plus any `## ` preface sections;
- per item: decision, recommendation (the option's name first), an optional
  `#### Diagram` figure, background with an Observed/Inferred/Unknown count,
  then option cards with pros (+) and cons (−) and hold/reject/edit controls;
  boundary, review record, and evidence stay one click away;
- answers save as they are given; a save that fails stays visible on its
  item with a retry, and the page never shows an answer the server lacks;
  clicking the active choice clears it without losing typed text; keys
  `j`/`k` move, `a`-`d` choose, `e`/`h`/`r` edit/hold/reject, `n` notes, `s`
  jumps to submit, `?` lists them; answer keys act only on the highlighted
  card;
- submit stays disabled until every item is answered, every edit is
  described, and the apply question is answered; the server enforces the same;
- submitting does not lock the page: the owner can change any answer and
  "Submit changes" again; submit stays disabled while nothing differs from the
  last submission, and the server refuses an empty resubmission;
- phones on the tailnet use the same URL: below the sidebar width a top-bar
  "Next ↓" jumps to the next unanswered decision (then to submit); touch
  screens get 44px targets, 16px fields (no iOS focus zoom), and no keyboard
  help; hold and reject leave the on-screen keyboard closed (edit opens it,
  its text is required); when the browser is back online or the page is
  shown again, it picks up answers given on another device and resends a
  save lost to a dropped connection, unless that item was answered again
  elsewhere meanwhile (the newer answer wins). Requests time out after 15 s
  so a stalled one cannot hold up later saves.

The page is rendered by [`scripts/questionnaire_page.py`](../scripts/questionnaire_page.py)
from [`assets/web/`](../assets/web/) (`page.html`, `page.css`, `page.js`);
change the look there, not in the server. `tests/test_page_browser.py`
drives `page.js` in headless Chromium. `validate-th-projects.sh` runs it with
a pinned Playwright and prints a `SKIP:` line when no Chromium launches;
`PLAYWRIGHT_CHROMIUM` points it at a specific build.

Answers persist as JSON under `~/.tmp/user-questionnaire/` (override with
`QUESTIONNAIRE_STATE_ROOT`), atomically written, keyed by the packet's
absolute path so any session can find them. The file on disk is the only
copy; the server and `ingest` each update it under one file lock, so a
running server and a concurrent ingest never lose each other's writes. The
page includes its displayed `packet_sha256` in every answer and submission.
The server rejects missing or stale versions before writing. Reload and
review a changed packet before the first save. The first item or apply
choice pins the version. Edits and normal ingestion then require the saved
version. Restore the reviewed content or use a new packet path for revised
questions.

The URL carries a random token. Anyone holding the link on a bound
interface can access the page, including the whole tailnet when fronted
by `tailscale serve`. Keep secrets out of packets.

### Submit poke and delta submissions

Each Submit appends a numbered snapshot (`submissions[]`) to the answers file;
answers changed afterwards are drafts until the next Submit. `watch <packet>`
is the poke: run it as a background command whose exit wakes the session. It
polls the answers file (default every 2 s; `--timeout N` exits 3), and once a
submission newer than `delivered_seq` exists it records that sequence as
delivered and prints one line:

```text
QUESTIONNAIRE_SUBMISSION {"seq":3,"since":1,"at":"…","collapsed":2,"apply_now":true,"changed":{"dec-two":{"kind":"pick","choice":"B","note":"fine","was":"hold"}},"unchanged":4}
```

- `changed` lists only items whose kind, choice, or note differs from the
  last delivered snapshot, with the new answer and a short `was`; unchanged
  items are only counted. The first delivery diffs against nothing, so it
  lists every answer.
- `apply_now` appears only when the apply answer changed.
- Several submits before the session re-arms merge into one delta
  (`collapsed` counts them), so a slow session is poked once, not per click.
- `--all` re-delivers every answer of the newest submission, for a session
  that lost the earlier deltas.
- `--ingest` runs `ingest` in the same lock and adds one line,
  `QUESTIONNAIRE_INGEST {"written":true,"needs_rework":["dec-two"]}` (keys
  `error` and `validator_errors` appear only when set). A refusal, such as a
  packet changed since answering, is reported there and leaves the packet
  untouched; the delta is still delivered.

Everything up to here is deterministic script work; the model spends tokens
only on the delta line. On a poke: ingest (or rely on `--ingest`), act only
on the changed items (an item that moved off a
previously routed decision needs its earlier routing revisited), then re-arm
`watch`. Delivery is at most once per sequence, across sessions: a second
watcher on the same packet sees nothing until the next Submit. Ingesting
rewrites the packet, so an open page shows "packet revised, reload"; the
answers carry over on reload.

`status <packet>` reports progress, submission count, and `delivered_seq`
(exit 0 once the owner has submitted at least once; `--wait N` polls).
`ingest <packet>` writes the latest submission into the packet:

| Owner action on the page | Item state | Owner decision record |
|---|---|---|
| Picks option A-D | `Agreed` | Choice `A` (+ note); post-answer review not required |
| Edits the choice | `Needs-rework` | Choice `Edited: …`; fresh scope and recommendation passes required before routing |
| Hold | `Held` | Choice `Held: <reason>`; the reason is the re-ask trigger |
| Reject all | `Rejected` | Choice `Rejected: <reason>` |

Multi-line owner text is kept as indented continuation lines of its field.
`ingest` validates the result before writing and leaves the packet untouched
on any error; the validator's placeholder check skips owner-written `Choice`
and `Owner edits` text, which is the owner's words, not author scaffolding.
Every record carries the actor/channel (`owner via questionnaire web form`,
token-gated, source address), the ISO timestamp the page recorded, the
unchanged authorization boundary, the canonical destination the author
pre-filled (else `Unrouted` until the applying agent names the owning
workflow), and `Routing evidence: Not routed`.
`ingest` refuses when the packet changed after the owner began answering
(`--force` to override after re-validating the framing) or when the owner has not
submitted (`--partial` ingests the current answered items, drafts included).
Re-ingesting after a later submission rewrites only the records whose answer
changed; each run reports the `submission` sequence it wrote. Its output's
`apply_now` field is the owner's answer to the apply offer: `true` authorizes
the routing checklist below for exactly this packet's `Agreed` and `Held`
items. A false or null value leaves them recorded. Partial ingestion,
failed validation and legacy records without a submitted snapshot cannot
establish an apply instruction. They return `apply_now: null` when reporting
results. Obtain a confirmed submission before routing those decisions.

## One-question walkthrough

For each item, present:

1. the decision needed and why now;
2. the recommendation in one sentence;
3. 2-5 bullets of decisive background;
4. options labeled A-D, each with concise pros and cons; and
5. a direct request for the letter, an edited choice, defer, or reject.

Ask exactly one decision per turn. Record the answer in the packet immediately,
including authenticated channel, timestamp, normalized choice, any owner edit,
final authorization boundary, and canonical destination. Then restate the
recorded decision in one sentence and advance.

At the start of each walkthrough session, and before presenting an item whose
drift-prone evidence may have changed, refresh its tracker/dependency/current-head
facts. If framing changed, return it to `Draft` and re-review it.

An ambiguous answer is not approval. Ask one narrow clarification if multiple
interpretations would cause materially different changes. A request for more
evidence keeps the item `Held`; refresh it before asking again.

A materially edited option or broadened boundary is a new decision artifact:
record it, set `Needs-rework`, and obtain fresh scope and recommendation passes
before routing it. A plain selection of an existing option needs no post-answer
review. An explicit rejection becomes `Rejected`.

## Apply offer at the end of the walkthrough

When the last pending item has been answered, ask one closing question: apply
the recorded decisions now, or leave them recorded for later. Summarize first
which items are `Agreed`, `Held`, or `Rejected` and where each would be routed.
A "yes" authorizes routing of exactly those records through the checklist
below; it is not approval of any external, live, deployment, or merge action,
and it never extends to items answered in another packet. A "no" leaves every
item recorded with routing evidence `Not routed`.

## Applying decisions

Explicit permission to "apply", "update the beads/specs", or equivalent is a
separate routing gate. The questionnaire records and transports the signoff; it
does not mutate canonical project or external/live state itself. Before handing
off to the owning workflow:

- re-read every `Agreed` item and its exact authorization boundary;
- refresh tracker status, dependencies, current commit/base, active PRs, and
  overlapping ownership;
- stop if the governing artifact changed enough to invalidate the choice;
- identify and invoke the canonical owning protocol—project-shape doctrine
  amendment, project-feature-request/OpenSpec, project-direction/Beads, or the
  relevant operational workflow—and provide the exact decision record;
- require that workflow to remove only blockers actually satisfied by the
  recorded decision;
- require that workflow to write the decision's *result* into stateful docs
  (doctrine, specs, contracts) as present-tense intent, rewriting in place;
  the packet is the audit trail, so no "owner decided X on <date>" text lands
  in those docs;
- retain every external, runtime, privileged, destructive, data-policy,
  deployment, and merge gate; the owning workflow must obtain any required
  explicit authorization separately from the questionnaire packet;
- validate the resulting tracker/spec graph; and
- record exact routing and downstream evidence in the packet.

### Update tracker artifacts

In a Beads-backed project the direction/Beads workflow performs these updates
(`/th-projects`); elsewhere use the project's tracker equivalent:

1. Search open and blocked items for each decision first; update a matching
   item instead of filing a duplicate.
2. For each `Agreed` item, file or update one work item per cohesive outcome
   (see `../../references/work-allocation.md`). Each carries the decision ID,
   the owner's choice, the recorded timestamp, the packet path, and the final
   authorization boundary verbatim, plus the tracker's readiness fields.
   Group several decisions from one packet under one parent when that keeps
   them reviewable together.
3. Keep every separate gate as an explicit step or dependency: a doctrine
   change lands as a PR the owner merges; an environment, deployment, or live
   step names the separate approval it still needs.
4. For each `Held` item, note the re-ask trigger and the status-quo default on
   the item whose completion triggers it.
5. Append a short note to existing items the decision affects (parents,
   superseded or re-scoped work). Do not force-close an item assigned to the
   owner; note that it is ready to close instead.
6. Lint or validate the new and changed items, then write their IDs into each
   packet item's routing evidence and set the item `Applied` (or leave it
   `Held`).

For Beads, owner input can satisfy an owner-decision dependency without making
an implementation leaf runnable. A leaf is runnable only when its packet is
complete, all dependencies clear, no ownership overlap exists, and no other
gate remains.

## State transitions

```text
Draft -------------> Review-ready -> Agreed -> Applied
  |                       |            |
  +-> Needs-rework <------+            +-> Held
Review-ready -> Held | Rejected | Superseded
```

Never collapse `Review-ready` into `Agreed`, or `Agreed` into `Applied`.

## Final reconciliation

Report separately:

- canonical owning workflows invoked and artifacts they report updated;
- items unblocked and why;
- items still blocked and the remaining exact gate;
- items held/superseded;
- validation commands and outcomes; and
- external actions intentionally not taken.

If applying many decisions, use a table keyed by stable ID. Avoid claiming the
whole packet is complete when even one authorization boundary remains open.
