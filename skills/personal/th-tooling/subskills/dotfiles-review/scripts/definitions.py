#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""From the dotfiles root, check explicit reviewed paths for duplicate definitions."""

import argparse
import io
import sys
from pathlib import Path
import re
import stat
import subprocess
from collections import defaultdict

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "audit-skill-hygiene" / "scripts"))
from skill_usage_audit import open_regular_input


def allowed(path: Path) -> bool:
    if path.parts[:1] not in (("home_rcs",), ("to_source",), (".config",)) and path != Path("bootstrap.sh"):
        return False
    if ".." in path.parts or not re.fullmatch(r"[A-Za-z0-9_./+-]+", str(path)):
        return False
    if re.search(r"machine.specific|password|credential|secret|token|auth|private|\.env|key|\.pem|\.ssh|_rsa|_ed25519|_ecdsa|_dsa|\.p12|\.pfx|\.gpg", str(path), re.I):
        return False
    for parent in reversed(path.parents):
        if not stat.S_ISDIR(parent.lstat().st_mode):
            return False
    metadata = path.lstat()
    if not stat.S_ISREG(metadata.st_mode) or metadata.st_nlink != 1:
        return False
    for args, expected in ((["ls-files", "--error-unmatch"], 0), (["check-ignore", "--no-index"], 1)):
        result = subprocess.run(["git", *args, "--", str(path)], capture_output=True)
        if result.returncode != expected:
            return False
    return True


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("files", nargs="+", type=Path)
    paths = sorted(set(parser.parse_args().files))
    definitions = defaultdict(list)
    sensitive = []
    try:
        if not all(allowed(path) for path in paths):
            parser.error("disallowed input or Git probe failure")
        for path in paths:
            with io.TextIOWrapper(open_regular_input(path), encoding="utf-8") as stream:
                for number, line in enumerate(stream, 1):
                    location = f"{path}:{number}"
                    if re.search(r"secret|passw|token|credential|api.?key|private.?key", line, re.I):
                        sensitive.append(location)
                        continue
                    match = re.match(r"\s*(?:alias\s+|export\s+|function\s+)([\w-]+)\b|\s*([\w-]+)\s*\(\)", line)
                    if match:
                        kind = "export" if line.lstrip().startswith("export ") else "command"
                        definitions[kind, match[1] or match[2]].append(location)
    except (OSError, UnicodeError):
        parser.error("input unavailable")
    for location in sensitive:
        print("Review sensitive line", location)
    for (kind, name), locations in sorted(definitions.items()):
        if len(locations) > 1:
            print(kind, name, *locations)


if __name__ == "__main__":
    main()
