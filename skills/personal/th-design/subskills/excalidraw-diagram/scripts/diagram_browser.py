# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.65.3"]
# ///
"""Run the pinned viz editor in an isolated page. No server or public CDN."""

from __future__ import annotations

import os
from contextlib import contextmanager

from diagram_io import EDITOR, VIZ

ORIGIN = "https://diagram.invalid/"


@contextmanager
def editor_page(*, size=(1280, 800), scale=1, convert=False):
    from playwright.sync_api import Error, sync_playwright

    # Nothing else is reachable, including another site on the same machine.
    fonts = {ORIGIN + f.relative_to(EDITOR).as_posix(): f for f in (EDITOR / "fonts").rglob("*.woff2")}

    def local_only(route):
        path = fonts.get(route.request.url)
        if path:
            route.fulfill(path=path, content_type="font/woff2", headers={"Access-Control-Allow-Origin": "*"})
        else:
            route.abort()

    with sync_playwright() as playwright:
        try:
            # The headless shell otherwise rounds each glyph to whole pixels,
            # shifting labels, boxes and connectors relative to full Chromium.
            browser = playwright.chromium.launch(
                executable_path=os.environ.get("PLAYWRIGHT_CHROMIUM"),
                args=["--font-render-hinting=none"],
            )
            with browser:
                page = browser.new_page(
                    viewport={"width": size[0], "height": size[1]}, device_scale_factor=scale,
                    locale="en-US", timezone_id="UTC", service_workers="block",
                )
                page.route("**/*", local_only)
                page.set_content('<style>body{margin:0}svg{display:block}</style>')
                page.evaluate("origin => {window.EXCALIDRAW_ASSET_PATH = origin}", ORIGIN)
                page.add_script_tag(path=EDITOR / "editor.js")
                if convert:
                    page.add_script_tag(path=EDITOR / "mermaid-convert.js")
                    page.add_script_tag(path=VIZ / "web" / "scene.js")
                yield page
        except Error as exc:
            if "Executable doesn't exist" in str(exc):
                raise ValueError("Install Chromium with uv run scripts/render_excalidraw.py --install-browser") from exc
            raise ValueError(str(exc).split("\n    at ")[0][:1200]) from exc
