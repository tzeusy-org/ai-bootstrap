"""Browser tier: the template's page.js against a real server in headless Chromium.

Skips unless Playwright and a Chromium build are available. Standalone:

    uv run --with pytest --with playwright pytest -q tests/test_page_browser.py

Covers what the stdlib suite cannot see: Mermaid drawing, the Mermaid-seeded
Excalidraw editor saving an edit to disk without reloading itself, the error
report that `viz.py status` reads, live reload, and expand.
"""

from __future__ import annotations

import importlib.util
import os
import json
import sys
import threading
from pathlib import Path

import pytest

playwright_api = pytest.importorskip("playwright.sync_api")

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "viz.py"
spec = importlib.util.spec_from_file_location("viz", SCRIPT)
viz = importlib.util.module_from_spec(spec)
sys.modules["viz"] = viz
spec.loader.exec_module(viz)
viz.Handler.log_message = lambda *args, **kwargs: None

PAGE = """---
title: Browser demo
---

## One

```mermaid
flowchart LR
  A --> B
```

```excalidraw
file: arch.excalidraw
height: 420
---
flowchart TD
  A[Gateway] --> B[Orders]
```

## Two

```mermaid
flowchart LR
  A -->
  ((
```
"""


@pytest.fixture()
def site(tmp_path):
    (tmp_path / "demo").mkdir()
    (tmp_path / "demo" / "page.md").write_text(PAGE)
    httpd = viz.VizServer(("127.0.0.1", 0), tmp_path.resolve(), "tok")
    threading.Thread(target=httpd.serve_forever, daemon=True).start()
    yield tmp_path, f"http://127.0.0.1:{httpd.server_address[1]}/tok/a/demo/"
    httpd.closing.set()
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture(scope="module")
def browser():
    with playwright_api.sync_playwright() as playwright:
        try:
            chromium = playwright.chromium.launch(executable_path=os.getenv("PLAYWRIGHT_CHROMIUM"))
        except playwright_api.Error as exc:
            if os.getenv("CI") or os.getenv("PLAYWRIGHT_CHROMIUM"):
                raise
            pytest.skip(f"no Chromium for Playwright: {str(exc).splitlines()[0]}")
        yield chromium
        chromium.close()


def test_page_draws_edits_reports_and_reloads(site, browser):
    root, url = site
    scene = root / "demo" / "arch.excalidraw"
    page = browser.new_page(viewport={"width": 1300, "height": 900})
    failures: list[str] = []
    saves: list[dict[str, str]] = []
    page.on("request", lambda req: saves.append(req.headers) if req.method == "PUT" else None)
    page.on("pageerror", lambda exc: failures.append(str(exc)))
    page.on("response", lambda r: failures.append(f"{r.status} {r.url}") if r.status >= 400 else None)
    page.goto(url)

    # Mermaid: the good block draws, the broken one shows its error in place.
    page.wait_for_selector("#fig-1 svg")
    page.wait_for_selector("#fig-3 .fig-error")
    assert "A --&gt;" in page.inner_html("#fig-3 .fig-error")

    # Excalidraw: the Mermaid seed becomes a scene on disk, shown as a picture.
    figure = page.locator("#fig-2")
    figure.scroll_into_view_if_needed()
    figure.get_by_role("button", name="Edit").wait_for()
    assert saves[0]["if-none-match"] == "*"
    seeded = json.loads(scene.read_text())
    assert seeded["type"] == "excalidraw" and len(seeded["elements"]) >= 3
    box = figure.locator(".ex-host").bounding_box()
    before = page.evaluate("scrollY")
    page.mouse.move(box["x"] + 300, box["y"] + 200)
    page.mouse.wheel(0, 200)
    page.wait_for_timeout(200)
    assert page.evaluate("scrollY") > before, "a resting diagram must not trap page scroll"

    # Editing writes back to the file, and the page does not reload on its own save.
    figure.scroll_into_view_if_needed()
    page.evaluate("window.__same_document = true")
    figure.get_by_role("button", name="Edit").click()
    page.locator("[data-testid=toolbar-rectangle]").first.click(force=True)
    box = figure.locator(".ex-host").bounding_box()
    page.mouse.move(box["x"] + 760, box["y"] + 230)
    page.mouse.down()
    page.mouse.move(box["x"] + 900, box["y"] + 330, steps=5)
    page.mouse.up()
    figure.locator(".fig-state[data-state=saved]").wait_for()
    assert "if-none-match" not in saves[-1]
    assert len(json.loads(scene.read_text())["elements"]) == len(seeded["elements"]) + 1
    figure.get_by_role("button", name="Done").click()
    page.wait_for_timeout(1500)
    assert page.evaluate("window.__same_document === true")

    # The browser's verdict reaches the server for `viz.py status`.
    report = json.loads((root / ".viz" / "reports" / "demo.json").read_text())
    assert report["figures"] == 3
    assert [item["figure"] for item in report["errors"]] == ["fig-3"]

    # Expand and close from the keyboard.
    page.locator("body").click(position={"x": 5, "y": 300})
    page.keyboard.press("f")
    assert page.locator(".fig.expanded").count() == 1
    page.keyboard.press("Escape")
    assert page.locator(".fig.expanded").count() == 0

    # A change on disk reloads the page.
    source = root / "demo" / "page.md"
    source.write_text(source.read_text().replace("## Two", "## Changed"))
    page.wait_for_selector("h2#changed")
    assert failures == []
    page.close()
