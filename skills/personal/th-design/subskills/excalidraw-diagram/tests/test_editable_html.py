# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.65.3", "pytest"]
# ///
"""Use the actual editor offline in a sandboxed frame and reopen its downloads."""

import json
import os
import sys
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from diagram_html import editable_html
from diagram_io import binding_errors

SKILL = Path(__file__).resolve().parents[1]


def mounted(page):
    frame = page.frames[-1]
    expect(frame.locator("#edit")).to_be_enabled(timeout=15000)
    frame.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
    return frame


def test_portable_edit_survives_both_downloads(tmp_path):
    payload = "</script><script>window.executed = true</script>@@TITLE@@"
    scene = json.loads((SKILL / "tests/output/skill-workflow.excalidraw").read_bytes())
    scene["appState"]["collaborators"] = {"ignored": "private state"}
    scene["elements"].append({"id": "old", "type": "text", "text": "private state", "isDeleted": True})
    scene["files"]["deleted"] = {"dataURL": "private state"}
    label = next(item for item in scene["elements"] if item.get("containerId") == "source")
    label["text"] = label["originalText"] = payload
    artifact = editable_html(scene, "Release </title>" + payload)
    assert b"private state" not in artifact
    (tmp_path / "diagram.html").write_bytes(artifact)
    parent = tmp_path / "index.html"
    parent.write_text(
        '<style>body{margin:0;height:200vh}</style><iframe title="Flow" src="diagram.html" '
        'sandbox="allow-scripts allow-downloads" style="border:0;width:100%;height:720px"></iframe>'
    )
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(executable_path=os.getenv("PLAYWRIGHT_CHROMIUM"))
        page = browser.new_page(viewport={"width": 1100, "height": 800}, offline=True)
        failures = []
        page.on("pageerror", lambda err: failures.append(str(err)))
        page.on("console", lambda msg: failures.append(msg.text[:120]) if msg.type == "error" else None)
        page.on("request", lambda req: failures.append(req.url[:100]) if req.url.startswith("http") else None)
        page.goto(parent.as_uri())
        frame = mounted(page)
        assert frame.evaluate("typeof window.executed") == "undefined"
        assert payload in frame.locator("#description").text_content()
        assert frame.locator("#canvas").evaluate("host => host.inert")

        # A touch-sized viewport needs a readable zoom and an exit back to page scrolling.
        page.set_viewport_size({"width": 355, "height": 800})
        assert frame.evaluate("document.documentElement.scrollWidth <= innerWidth")
        frame.evaluate("() => new Promise(done => requestAnimationFrame(() => requestAnimationFrame(done)))")
        zoom = frame.evaluate("api.getAppState().zoom.value")
        frame.get_by_role("button", name="Zoom in").click()
        assert frame.evaluate("api.getAppState().zoom.value") > zoom
        assert not frame.locator("#canvas").evaluate("host => host.inert")
        before = frame.evaluate("api.getAppState().scrollX")
        page.mouse.move(120, 420)
        page.mouse.down()
        page.mouse.move(200, 420, steps=6)
        page.mouse.up()
        assert frame.evaluate("api.getAppState().scrollX") != before
        frame.locator("#fit").click()
        assert frame.locator("#canvas").evaluate("host => host.inert")

        page.set_viewport_size({"width": 1100, "height": 800})
        frame.locator("#edit").focus()
        page.keyboard.press("Enter")
        expect(frame.locator("#edit")).to_have_text("Done")
        frame.locator("[data-testid=toolbar-rectangle]").first.click(force=True)
        page.mouse.move(855, 300)
        page.mouse.down()
        page.mouse.move(985, 390, steps=6)
        page.mouse.up()
        expect(frame.locator("#status")).to_contain_text("Changes in this tab")
        frame.locator("#edit").click()

        for name, suffix in [("native", "excalidraw"), ("copy", "html")]:
            frame.locator("summary").click()
            with page.expect_download() as download:
                frame.locator("#" + name).click()
            download.value.save_as(tmp_path / f"saved.{suffix}")

        saved = json.loads((tmp_path / "saved.excalidraw").read_bytes())
        assert len(saved["elements"]) == len(scene["elements"])  # one tombstone removed, one rectangle added
        assert saved["elements"][-1]["type"] == "rectangle"
        assert saved["elements"][-1]["strokeColor"] == "#ffffff"
        assert not binding_errors(saved)
        page.goto((tmp_path / "saved.html").as_uri())
        reopened = mounted(page)
        assert reopened.evaluate("typeof window.executed") == "undefined"
        assert reopened.evaluate("JSON.parse(document.getElementById('scene').textContent)") == saved
        assert reopened.evaluate("api.getSceneElements().length") == len(saved["elements"])
        assert not failures
        browser.close()
