# Beads (bd)

- Track multi-step work as beads issues; `bd --help` has the full command reference.
- Find work: `bd ready`, `bd show <id>`; claim with `bd update <id> --claim`.
- New work: `bd create --title=... --description=... --type=task|bug|feature --priority=0-4`.
- Finish: `bd close <id> --reason=...`.
- Never run `bd edit` (opens an interactive editor).
- Do not commit, push, or run any dolt sync without the owner's approval.
