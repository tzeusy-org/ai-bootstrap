---
name: user-run-scripts
description: >
  Use for an authorized step requiring a user terminal, such as “needs interactive sudo”, “manual consent” or “run this yourself”.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Sonnet 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Requires Bash, Python 3, awk and an unprivileged user terminal on Linux or macOS.
---

# User-Run Scripts

Handle routine work directly. Use this handoff only when the approved
operation genuinely requires the user. Never bypass policy, collect
credentials, pipe passwords to sudo or ask for pasted secrets.

Before presenting the script or run command, disclose three items.

- **What it does** identifies the exact operation and why it needs the user.
- **Risk** covers elevated access, destructive effects and service impact.
- **State changes** names affected resources, including local output files.

Copy [the template](scripts/template.sh) outside the repo into a private
location. Set a short kebab-case slug. Replace the probe and validator
together. See [the disk example](references/worked-example-root-disk-audit.md)
for a privileged variant. Test with fake commands and a temporary home.

Have the user run `bash <script>` as their normal account. Elevate only
individual approved commands. Keep all output handling unprivileged.
Project allowlisted fields before writing, never log raw streams, and
validate every required result before publishing. On failure stop, leave
the previous latest intact and report the failed step without raw output.

After success verify that `~/.tmp/<slug>/latest` points to a **new** private
run directory directly under the expected parent. Read only verified,
regular summary files there. Never assume a stale result is current or ask
the user to paste logs.
