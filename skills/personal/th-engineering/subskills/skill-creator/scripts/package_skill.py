#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6"]
# ///
"""Package SKILL.md and explicitly selected files in a new ZIP."""

import argparse
import os
import shutil
import tempfile
import zipfile
from pathlib import Path

from quick_validate import valid_name, validate_skill


def stage_file(root, staged, entry):
    relative = Path(entry)
    if relative.anchor or "\\" in entry or ":" in entry or not relative.parts:
        raise ValueError("Expected a relative file path")
    source = root
    for part in relative.parts:
        source = source / part
        if part.startswith(".") or part == "__pycache__" or source.is_symlink():
            raise ValueError(f"Hidden paths, traversal, caches and links are excluded: {entry}")
    if not source.is_file() or source.stat().st_nlink != 1:
        raise ValueError(f"Expected a regular, unlinked file: {entry}")
    target = staged / relative
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy(source, target)
    return target


def package_skill(skill_path, output_dir=None, include=()):
    try:
        source = Path(skill_path)
        root = source.resolve(strict=True)
        if source.is_symlink() or not root.is_dir() or not valid_name(root.name):
            raise ValueError("Expected a skill directory named with a valid slug")
        output = Path(output_dir or ".").resolve()
        archive = output / f"{root.name}.zip"
        if output.is_relative_to(root) or archive.exists() or archive.is_symlink():
            raise ValueError("Choose a new archive path outside the skill directory")

        # Validate exactly what ships. Never scan unlisted files or rely on
        # references that only exist in the author's source tree.
        with tempfile.TemporaryDirectory() as tmp:
            staged = Path(tmp) / root.name
            files = {stage_file(root, staged, entry) for entry in ("SKILL.md", *include)}
            valid, message = validate_skill(staged, staged=True)
            print(message)
            if not valid:
                return None

            output.mkdir(parents=True, exist_ok=True)
            with tempfile.TemporaryDirectory(dir=output) as work:
                candidate = Path(work) / archive.name
                with zipfile.ZipFile(candidate, "x", zipfile.ZIP_DEFLATED) as bundle:
                    for file in sorted(files):
                        bundle.write(file, file.relative_to(staged.parent))
                # Publish only complete archives and never replace a racing writer.
                os.link(candidate, archive)
        print(f"Packaged {len(files)} file(s) into {archive}")
        return archive
    except (OSError, ValueError, RuntimeError, zipfile.LargeZipFile) as exc:
        print(f"Cannot package skill: {exc}")
        return None


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_path")
    parser.add_argument("output_dir", nargs="?", default=".")
    parser.add_argument("--include", action="append", default=[], metavar="FILE",
                        help="include this reviewed, skill-relative file (repeatable)")
    args = parser.parse_args()
    raise SystemExit(0 if package_skill(args.skill_path, args.output_dir, args.include) else 1)
