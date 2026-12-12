# Checking a protected directory

Use the template’s publication logic unchanged. For an authorized aggregate
size check of a fixed directory, replace the probe with
`sudo -- du -sk /var/lib/example` piped directly to an unprivileged filter
that accepts exactly one row and projects only its numeric first field as
`used_kib`. Keep authentication on the terminal and diagnostic text out
of logs. The existing summary validator checks that same field.

Disclose the operation before offering the command.

- **What it does** measures one protected directory with elevated read access.
- **Risk** includes disk load and access to private directory metadata.
- **State changes** include a private summary under ~/.tmp/root-disk-audit
  and replacement of its latest link after validation. The target is unchanged.

The user runs the script as an ordinary account. Confirm the new summary
belongs to this run before interpreting its count.
