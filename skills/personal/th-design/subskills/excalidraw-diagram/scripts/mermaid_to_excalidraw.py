#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.65.3"]
# ///
"""Convert Mermaid to an editable .excalidraw scene using the local viz bundles."""

from __future__ import annotations

import argparse
import json
import re
import sys
from dataclasses import asdict
from pathlib import Path

from diagram_browser import editor_page
from diagram_html import editable_html
from diagram_io import binding_errors, check_output, validate_excalidraw, write_output
from render_excalidraw import export_image, lint_layout_warnings, load_theme_catalog


def mermaid_source(text: str, block: int | None) -> str:
    """Read raw Mermaid or one top-level fenced Mermaid definition."""
    lines = text.lstrip("\ufeff").splitlines()
    blocks = []
    i = 0
    while i < len(lines):
        match = re.match(r"^ {0,3}(`{3,}|~{3,})(.*)$", lines[i])
        i += 1
        if not match:
            continue
        fence, info = match.groups()
        start = i
        close = re.compile(r"^ {0,3}" + fence[0] + "{" + str(len(fence)) + r",}\s*$")
        while i < len(lines) and not close.fullmatch(lines[i]):
            i += 1
        if info.strip().lower() == "mermaid":
            if i == len(lines):
                raise ValueError(f"Unclosed Mermaid fence on line {start}")
            blocks.append(lines[start:i])
        i += 1

    if len(blocks) > 1 and block is None:
        raise ValueError(f"Found {len(blocks)} Mermaid blocks. Select --block 1 through {len(blocks)}.")
    if block is not None and not 1 <= block <= len(blocks):
        raise ValueError(f"Requested block {block}, found {len(blocks)} Mermaid blocks")
    source = "\n".join(blocks[(block or 1) - 1] if blocks else lines).strip()
    if not source:
        raise ValueError("Empty Mermaid input")
    return source


def build(source: str, output: Path, args: argparse.Namespace) -> dict[Path, bytes]:
    theme = load_theme_catalog().get_theme(args.theme)
    with editor_page(convert=True) as page:
        scene = page.evaluate("([text, theme]) => DiagramTools.fromMermaid(text, theme)", [source, asdict(theme)])
        errors = validate_excalidraw(scene) or binding_errors(scene)
        if errors:
            raise ValueError("; ".join(errors))
        for warning in lint_layout_warnings(scene):
            print(f"WARNING: {warning}", file=sys.stderr)
        encoded = json.dumps(scene, indent=2, allow_nan=False, ensure_ascii=False, sort_keys=True)
        outputs = {output: (encoded + "\n").encode("utf-8")}
        if args.svg:
            outputs[output.with_suffix(".svg")] = export_image(page, scene, "svg")
    if args.html:
        outputs[output.with_suffix(".html")] = editable_html(scene, args.title or output.stem)
    return outputs


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", help="Mermaid or Markdown file, or - for stdin")
    parser.add_argument("-o", "--output", type=Path, help="Destination .excalidraw file (default: beside input)")
    parser.add_argument("--block", type=int, help="Fenced Mermaid block to convert, numbered from 1")
    parser.add_argument("-t", "--theme", help="Name from references/themes/catalog.json")
    parser.add_argument("--html", action="store_true", help="Also write a portable editable .html file")
    parser.add_argument("--title", help="Accessible title for the HTML document")
    parser.add_argument("--svg", action="store_true", help="Also write a static .svg preview")
    parser.add_argument("--force", action="store_true", help="Replace differing outputs, including any reader edits")
    args = parser.parse_args()
    source = None if args.input == "-" else Path(args.input)
    if not source and not args.output:
        parser.error("Specify -o NAME.excalidraw with stdin")
    output = args.output or source.with_suffix(".excalidraw")
    if output.suffix != ".excalidraw":
        parser.error("Destination must end in .excalidraw")
    if args.title and not args.html:
        parser.error("--title requires --html")

    try:
        text = source.read_text(encoding="utf-8") if source else sys.stdin.read()
        outputs = build(mermaid_source(text, args.block), output, args)
        # Refuse conflicts across the whole set before publishing any artifact.
        for path, content in outputs.items():
            check_output(path, content, source=source, force=args.force)
        for path, content in outputs.items():
            write_output(path, content, source=source, force=args.force)
            print(path)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")


if __name__ == "__main__":
    main()
