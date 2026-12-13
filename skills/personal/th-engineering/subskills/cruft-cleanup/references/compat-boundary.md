# Compatibility boundary

A migration is atomic only if every required consumer and input can move
with it. A shared repository is evidence about source ownership. It says
little about the lifetime of deployed code or stored data.

## Decide before deleting

- **Atomic change.** All uses move in one release. Nothing persists the old
  representation and no supported client needs it. Update the callers and
  delete the old path, including aliases, tests and flags left solely for it.
- **Ongoing contract.** A supported public API, documented file format or
  retention promise is part of current behavior. Preserve it unless an
  authorized contract change retires it.
- **Transition.** Identify the specific old consumer, stored records, queued
  retries, mixed versions or rollback target that cannot move at once.
  Keep only the necessary boundary. Record the owner, target date, evidence
  needed for removal and verification for each supported combination.
- **Uncertain reach.** Check the release model, generated callers,
  integrations, persisted examples and actual support policy. If a material
  dependency remains unresolved, report the decision and missing evidence.
  Continue safe cleanup. Avoid both speculative shims and unverified removal.

For example, a private function rename shipped in one binary needs no alias.
A queue rename in that same repository can still strand old messages.
Verify which readers and writers overlap, test replay using an old fixture,
and retire the old reader only after the supported backlog and rollback
window are clear. A target date alone cannot prove that.
