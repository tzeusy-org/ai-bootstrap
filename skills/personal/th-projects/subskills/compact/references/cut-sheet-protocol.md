# Cut Sheet Protocol (Drafting & Phase B Apply)

Load when drafting an owner Cut Sheet packet or applying owner answers in Phase
B (see [`../SKILL.md`](../SKILL.md#3-owner-gates-cut-sheet)). Packet template
and web-surface commands live in
[`../../user-questionnaire/SKILL.md`](../../user-questionnaire/SKILL.md).

## Drafting the Packet (Phase A)

Default home: `~/.tmp/user-questionnaire/<repo>-<date>-compact/packet.md`. If
`last-compaction` already points to an unresolved `status=cut-sheet-pending`
packet for this repo, extend or surface that packet instead of creating a
duplicate.

1. **Batch large inventories:** group cuts by capability, subsystem, or guard
   family (aim for ≤15–20 scannable owner cards) while listing exact counts and
   every affected `REQ-` ID, change slug, bead ID, or PR number in the card's
   blast radius or evidence.
2. **Required card contents:**
   - Measured cost: LOC, 60-day commit count, CI impact, or live friction
     evidence, using exact bold freshness labels (`**[Observed]**`,
     `**[Inferred]**`, `**[Unknown]**`) required by `validate_questionnaire.py`.
   - Exact blast radius: every spec `REQ-` ID, active delta, open bead, code
     path, and citing test/guard removed together.
   - 2–3 distinct options (for dark/stale changes: `Archive/sync` if already
     shipped, `Ship now` next sprint, `Kill now`, or `Dated exception`).
   - `Authorization boundary`: cite
     [`../../../references/spec-format.md`](../../../references/spec-format.md)
     for one-commit compaction retirement on `Agreed` + `apply_now: true`; keep
     doctrine changes routed to `doctrine-amendment.md` and external actions
     (`gh pr close`) explicitly behind apply-time confirmation.
3. **Validator traps to avoid:** never quote raw `TODO`, `TBD`, `FIXME`, or
   `<UPPER>` placeholder tokens verbatim in card prose (`validate_questionnaire.py`
   flags them as unfinished scaffolding — paraphrase or lowercase instead).
4. **Review & serve:** run `user-questionnaire`'s independent adversarial
   review, validate with `validate_questionnaire.py <packet>
   --require-review-ready`, serve with `questionnaire_web.py serve <packet>`,
   and end the compaction report with `QUESTIONNAIRE_URL=`. Without a subagent
   facility for independent review, walk the owner through items live in chat
   or leave the packet `Draft` (`serve` refuses unreviewed drafts).

## Applying Answers (Phase B)

1. **Ingest first:** run `questionnaire_web.py ingest <packet>` so browser
   submissions write back into `packet.md`.
2. **Branch by state and `apply_now`:**
   - `apply_now` is `false` or `null` → leave items recorded and unapplied; do
     not mutate the repo.
   - `Edited` (`Needs-rework`) → revise framing and re-run independent
     adversarial review before applying; keep the web server running.
   - `Agreed` with `apply_now: true` → re-verify `HEAD`, active deltas, live
     sprint claims, and citations before executing Step 4 of
     [`../SKILL.md`](../SKILL.md#4-apply) (one `compact:` / `compact(full):`
     commit listing retired `REQ-` IDs).
   - External actions (`gh pr close`) → obtain explicit apply-time confirmation
     from the owner, then post a brief explanatory comment before closing each
     PR.
3. **Update packet & validate:** for each handled item, update all three state
   fields that `validate_questionnaire.py` enforces in lockstep — (1) summary
   table `Decision state`, (2) section `**Decision state:**`, and (3) `####
   Owner decision record` `- Status:` — plus non-`pending` `- Routing
   evidence:` (commit SHA, closed bead/PR IDs). Re-validate with
   `validate_questionnaire.py <packet>` (**without** `--require-review-ready`,
   which rejects `Applied`).
4. **Settlement gate:** run `questionnaire_web.py stop <packet>` and update
   `last-compaction` to `status=applied; packet=none` **only** when zero items
   remain `Review-ready`, `Needs-rework`, or awaiting apply/external
   confirmation. If any item remains open, keep the server running and keep
   `status=cut-sheet-pending; packet=<packet>`.
