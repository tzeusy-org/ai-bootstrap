# /// script
# requires-python = ">=3.11"
# ///
"""Build a portable HTML editor with the pinned viz runtime and embedded fonts."""

from __future__ import annotations

import base64
import gzip
import html
import json
import re

from diagram_io import EDITOR, ROOT, VIZ

TEMPLATE = ROOT / "assets" / "editor.html"


def bundled_editor() -> str:
    script = (EDITOR / "editor.js").read_text(encoding="utf-8")
    css = (EDITOR / "editor.css").read_text(encoding="utf-8")
    # The viz build deliberately omits the CJK font chunks. Use the SDK's
    # local-font marker so loading a page never tries its CDN fallback.
    script = re.sub(r"\./fonts/Xiaolai/[^\"]+\.woff2", "local:", script)
    # The SDK accepts a data URI in place of a font path. A static iframe
    # (including file:// and an opaque sandbox origin) needs no font server.
    for path in sorted((EDITOR / "fonts").rglob("*.woff2")):
        url = "data:font/woff2;base64," + base64.b64encode(path.read_bytes()).decode("ascii")
        if path.parent.name == "Assistant":
            weight = {"Regular": 400, "Medium": 500, "SemiBold": 600, "Bold": 700}[path.stem.split("-")[-1]]
            css = css.replace(f"src:url() format(\"woff2\");font-weight:{weight}",
                              f"src:url({url}) format(\"woff2\");font-weight:{weight}")
        else:
            script = script.replace("./" + path.relative_to(EDITOR).as_posix(), url)
    script += "\n" + (VIZ / "web" / "scene.js").read_text(encoding="utf-8")
    payload = json.dumps([css, script], ensure_ascii=False).encode("utf-8")
    return base64.b64encode(gzip.compress(payload, compresslevel=6, mtime=0)).decode("ascii")


def editable_html(data: dict, title: str) -> bytes:
    elements = [el for el in data["elements"] if not el.get("isDeleted")]
    used = {el["fileId"] for el in elements if el.get("fileId")}
    scene = {
        "type": "excalidraw", "version": 2,
        "source": "https://excalidraw.com",
        "elements": elements,
        "appState": {k: v for k, v in data.get("appState", {}).items()
                     if k in {"viewBackgroundColor", "gridSize", "excalidrawDiagramDirection",
                              "excalidrawDiagramTheme", "excalidrawDiagramMode"}},
        "files": {k: v for k, v in data.get("files", {}).items() if k in used},
    }
    # Keep even literal closing script tags inert. Replace once so labels
    # resembling a template token cannot acquire a second interpretation.
    values = {
        "TITLE": html.escape(title),
        "SCENE": json.dumps(scene, sort_keys=True, allow_nan=False, separators=(",", ":")).replace("<", "\\u003c"),
        "EDITOR": bundled_editor(),
    }
    template = TEMPLATE.read_text(encoding="utf-8")
    return re.sub(r"@@([A-Z]+)@@", lambda match: values[match[1]], template).encode("utf-8")
