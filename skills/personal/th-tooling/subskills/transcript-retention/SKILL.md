---
name: transcript-retention
description: >
  Use for “how big is my session history?”, “clean up old transcripts” or “plan transcript retention” while protecting usage evidence.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Requires Linux or macOS with du, Python 3 and gzip for compression.
---

# Transcript Retention

Inventory approved directories first. Use `du -sh` on explicit log, snapshot
and temporary directories, reporting missing paths and errors. For transcript
age estimates use this portable metadata-only inventory. It reports file
counts and bytes by modification month, never session names.

```bash
python3 - "$CLAUDE_EVENTS" "$CODEX_EVENTS" <<'PY'
import collections, datetime, os, pathlib, stat, sys
for index, root in enumerate(sys.argv[1:], 1):
    months = collections.defaultdict(lambda: [0, 0])
    errors = []
    if pathlib.Path(root).is_symlink() or not pathlib.Path(root).is_dir():
        print(index, "unavailable")
        continue
    for base, _, files in os.walk(root, onerror=errors.append):
        for name in files:
            if not name.endswith((".jsonl", ".jsonl.gz")):
                continue
            try:
                info = (pathlib.Path(base) / name).lstat()
                if stat.S_ISREG(info.st_mode):
                    month = datetime.datetime.fromtimestamp(info.st_mtime).strftime("%Y-%m")
                    months[month][0] += 1
                    months[month][1] += info.st_size
            except (OSError, ValueError, OverflowError) as error:
                errors.append(error)
    print(index, sorted(months.items()), "errors", len(errors))
PY
```

Protect plain JSONL throughout the longest required observation period,
at least 90 days for the [usage audit](../audit-skill-hygiene/SKILL.md).
Modification time is only a hint. Verify the newest event date locally
without exposing records. Keep unclear, active, linked, recently modified
(last seven days) or still-needed files untouched. Never touch SQLite
databases, WAL or SHM sidecars.

Beyond the protected period, propose compression up to 180 days and
deletion only beyond both thresholds. Report candidate counts, sizes,
dates, coverage gaps and effects on session resumption before changes.
Use a new private compressed copy, check it with `gzip -t` and compare its
decompressed bytes locally. Recheck inputs for changes. Get explicit
approval before deleting anything, including verified originals, rotated
logs or temporary files. Report actual space reclaimed and remaining
readable coverage. The audit cannot read compressed sessions.
