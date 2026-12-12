#!/usr/bin/env bash
# Copy, choose a task slug and replace the example probe and its validator.
# Invoke as the regular user. Only a specific approved probe may use sudo.
set -euo pipefail
umask 077
slug="CHANGE_ME"
if (( EUID == 0 )) || [[ ! $slug =~ ^[a-z0-9]+(-[a-z0-9]+)*$ ]]; then
    echo "Choose a task slug and run as your regular account." >&2
    exit 1
fi

# Reject links and directories another account can replace or write into.
outdir=$(python3 - "$slug" <<'PY'
import os, pathlib, stat, sys, tempfile
base = pathlib.Path.home()
if not base.is_absolute() or base.resolve() != base:
    sys.exit("Expected a physical home directory")
for directory in (base, base / ".tmp", base / ".tmp" / sys.argv[1]):
    if directory != base:
        directory.mkdir(mode=0o700, exist_ok=True)
    info = directory.lstat()
    if not stat.S_ISDIR(info.st_mode) or info.st_uid != os.getuid() or info.st_mode & 0o022:
        sys.exit("Unsafe output directory")
print(tempfile.mkdtemp(prefix="run-", dir=directory))
PY
)

# Example diagnostic. Project an allowlisted numeric field before any write.
# Keep authentication prompts on the TTY. Never capture raw stderr.
df -Pk / 2>/dev/null | awk '
    NR == 2 && $3 ~ /^[0-9]+$/ { print "used_kib=" $3; ok=1 }
    END { if (!ok || NR != 2) exit 1 }
' > "$outdir/summary.txt"

# Re-read the complete result before publishing. A failure leaves latest intact.
python3 - "$outdir" <<'PY'
import os, pathlib, re, sys
run = pathlib.Path(sys.argv[1])
summary = run / "summary.txt"
if summary.is_symlink() or not re.fullmatch(rb"used_kib=[0-9]+\n", summary.read_bytes()):
    sys.exit("Invalid result")
latest = run.parent / "latest"
if not latest.is_symlink() and latest.exists():
    sys.exit("Unexpected latest entry")
pending = run / ".publish"
pending.symlink_to(run.name)
os.replace(pending, latest)
PY
printf 'Verified result in %s\n' "$outdir"
