#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "playwright>=1.40.0",
# ]
# ///
"""Screenshot a local HTML or SVG figure so an agent can look at what it built.

Captures the file at each requested viewport width, optionally after a few
interactions, and reports console errors. Output is one line per screenshot
and one per error; exit status is 1 if the page raised any error.

Usage:
    uv run shot.py --install-browser
    uv run shot.py figure.html
    uv run shot.py figure.html --widths 1200,360
    uv run shot.py figure.html --action 'fill:#rate=0.9' --action 'click:#step'
    uv run shot.py figure.html --reduced-motion --dark

Actions run in order after load; a screenshot is taken at rest and after each:
    click:<css selector>
    fill:<css selector>=<value>     sets an input's value and fires input/change
    press:<key>                     e.g. press:ArrowRight
    wait:<milliseconds>
"""

from __future__ import annotations

import argparse
import subprocess
import sys
import tempfile
from pathlib import Path

INSTALL_HINT = "Run: uv run shot.py --install-browser"

SET_VALUE_JS = """(el, value) => {
  el.value = value;
  el.dispatchEvent(new Event('input', {bubbles: true}));
  el.dispatchEvent(new Event('change', {bubbles: true}));
}"""


def run_action(page, action: str) -> None:
    kind, _, arg = action.partition(":")
    if kind == "click":
        page.click(arg)
    elif kind == "fill":
        selector, sep, value = arg.rpartition("=")
        if not sep:
            raise ValueError(f"fill action needs selector=value: {action!r}")
        page.eval_on_selector(selector, SET_VALUE_JS, value)
    elif kind == "press":
        page.keyboard.press(arg)
    elif kind == "wait":
        page.wait_for_timeout(int(arg))
    else:
        raise ValueError(f"unknown action {action!r} (click, fill, press, wait)")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("input", nargs="?", type=Path, help="local .html or .svg file")
    parser.add_argument("--out", type=Path, default=Path("shots"), help="parent for a unique run directory (default: ./shots)")
    parser.add_argument("--widths", default="1200,360", help="comma-separated viewport widths (default: 1200,360)")
    parser.add_argument("--height", type=int, default=800, help="viewport height; capture is full-page (default: 800)")
    parser.add_argument("--action", action="append", default=[], help="interaction to run after load; repeatable")
    parser.add_argument("--settle", type=int, default=400, help="ms to wait before each screenshot (default: 400)")
    parser.add_argument("--reduced-motion", action="store_true", help="emulate prefers-reduced-motion: reduce")
    parser.add_argument("--dark", action="store_true", help="emulate prefers-color-scheme: dark")
    parser.add_argument("--install-browser", action="store_true", help="install Playwright Chromium, then exit")
    args = parser.parse_args()

    if args.install_browser:
        subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)
        return 0
    if args.input is None:
        parser.error("input is required unless --install-browser is used by itself")
    source = args.input.resolve()
    if not source.is_file():
        print(f"error: no such file: {source}", file=sys.stderr)
        return 2
    try:
        widths = [int(w) for w in args.widths.split(",") if w.strip()]
    except ValueError:
        parser.error("--widths must be comma-separated integers")
    if not widths or min(widths) <= 0 or len(set(widths)) != len(widths):
        parser.error("provide distinct positive viewport widths")
    args.out.mkdir(parents=True, exist_ok=True)
    scheme = "dark" if args.dark else "light"
    motion = "reduce" if args.reduced_motion else "no-preference"
    output = Path(tempfile.mkdtemp(prefix="run-", dir=args.out))

    from playwright.sync_api import Error as PlaywrightError
    from playwright.sync_api import sync_playwright

    errors: list[str] = []
    with sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(headless=True)
        except PlaywrightError as exc:
            print(f"error: could not launch Chromium: {str(exc).splitlines()[0]}", file=sys.stderr)
            print(INSTALL_HINT, file=sys.stderr)
            return 2
        try:
            for width in widths:
                context = browser.new_context(
                    viewport={"width": width, "height": args.height},
                    reduced_motion=motion,
                    color_scheme=scheme,
                )
                page = context.new_page()
                page.set_default_timeout(5000)  # a wrong selector should fail fast
                page.on("pageerror", lambda exc, w=width: errors.append(f"{w}px pageerror: {exc}"))
                page.on(
                    "console",
                    lambda msg, w=width: errors.append(f"{w}px console.error: {msg.text}")
                    if msg.type == "error"
                    else None,
                )
                page.goto(source.as_uri())
                steps = ["rest", *args.action]
                for index, step in enumerate(steps):
                    if index:
                        try:
                            run_action(page, step)
                        except (PlaywrightError, ValueError) as exc:
                            errors.append(f"{width}px action {step!r} failed: {str(exc).splitlines()[0]}")
                            break
                    page.wait_for_timeout(args.settle)
                    target = output / f"{source.stem}-{scheme}-{motion}-{width}-{index}.png"
                    page.screenshot(path=str(target), full_page=True)
                    print(f"{target}  ({width}px, {step})")
                context.close()
        finally:
            browser.close()

    for line in errors:
        print(f"ERROR {line}", file=sys.stderr)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
