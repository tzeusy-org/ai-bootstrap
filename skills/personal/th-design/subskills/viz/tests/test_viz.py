#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Renderer, checker, and HTTP surface of viz.py. Stdlib only: `uv run tests/test_viz.py`."""

from __future__ import annotations

import importlib.util
import io
import json
import os
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from unittest.mock import patch
from urllib.error import HTTPError
from urllib.request import Request, urlopen

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "viz.py"
spec = importlib.util.spec_from_file_location("viz", SCRIPT)
viz = importlib.util.module_from_spec(spec)
sys.modules["viz"] = viz
spec.loader.exec_module(viz)
viz.Handler.log_message = lambda *args, **kwargs: None  # keep test output to the results

PAGE = """---
title: Demo
summary: A *short* summary.
---

## First

Text with `code`, **bold**, and a [link](https://example.com).

```mermaid
%% caption: The flow.
flowchart LR
  A --> B
```

```excalidraw
file: arch.excalidraw
height: 300
---
flowchart TD
  A --> B
```

```stats
42 | Answers | all of them
```

### Sub

- one
  - nested
- [x] done

1. first
2. second

| a | b |
|---|--:|
| 1 | 2 |

> [!WARNING]
> Careful.

```python
print("<hi>")
```
"""


def errors(page):
    return [str(issue) for issue in page.issues if issue.level == "error"]


class RenderTests(unittest.TestCase):
    def test_page_renders_every_block(self):
        page = viz.render_page(PAGE)
        self.assertEqual(errors(page), [])
        self.assertEqual((page.title, page.summary), ("Demo", "A *short* summary."))
        self.assertEqual(page.toc, [(2, "first", "First"), (3, "sub", "Sub")])
        self.assertEqual(page.scenes, {"arch.excalidraw"})
        self.assertEqual(page.visuals, 3)
        body = page.body
        self.assertIn('<pre class="mermaid-src">flowchart LR\n  A --&gt; B</pre>', body)
        self.assertIn("<figcaption>The flow.</figcaption>", body)
        self.assertIn('data-file="arch.excalidraw" style="--fig-h:300px"', body)
        self.assertIn('<pre class="seed" hidden>flowchart TD', body)
        self.assertIn('<span class="stat-value">42</span>', body)
        self.assertIn("<ul><li>one<ul><li>nested</li></ul></li><li><input", body)
        self.assertIn("<ol><li>first</li><li>second</li></ol>", body)
        self.assertIn('<td class="a-right">2</td>', body)
        self.assertIn('class="callout callout-warning"', body)
        self.assertIn("print(&quot;&lt;hi&gt;&quot;)", body)
        self.assertIn('<a href="https://example.com" target="_blank" rel="noopener">link</a>', body)

    def test_text_is_escaped_and_unsafe_targets_refused(self):
        page = viz.render_page("---\ntitle: T\n---\n\nA <script>x</script> [bad](javascript:alert(1)) and ![i](data:image/png;base64,AAAA)\n")
        self.assertNotIn("<script>", page.body)
        self.assertNotIn("href=", page.body)
        self.assertNotIn("<img", page.body)
        self.assertEqual(len(errors(page)), 2)

    def test_checks_report_problems(self):
        cases = {
            "## No title\n": "frontmatter needs a `title:`",
            "---\ntitle: T\n---\n```mermaid\n```\n": "mermaid block is empty",
            "---\ntitle: T\n---\n```excalidraw\nfile: ../x.excalidraw\n```\n": "excalidraw block needs",
            "---\ntitle: T\n---\n```excalidraw\nfile: a.excalidraw\ncolour: red\n```\n": "unknown key 'colour'",
            "---\ntitle: T\n---\n```excalidraw\nfile: a.excalidraw\nheight: 9\n```\n": "height must be",
            "---\ntitle: T\n---\n```stats\njust one cell\n```\n": "stats line needs",
            "---\ntitle: T\n---\n```python\nx = 1\n": "code fence is never closed",
        }
        for text, expected in cases.items():
            with self.subTest(expected=expected):
                self.assertTrue(any(expected in error for error in errors(viz.render_page(text))), errors(viz.render_page(text)))

    def test_checks_against_files_on_disk(self):
        with tempfile.TemporaryDirectory() as tmp:
            directory = Path(tmp)
            (directory / "bad.excalidraw").write_text("{}")
            text = "---\ntitle: T\n---\n```excalidraw\nfile: bad.excalidraw\n```\n```embed\nfile: gone.html\n```\n![x](gone.png)\n"
            found = errors(viz.render_page(text, directory))
            self.assertTrue(any("not an Excalidraw scene" in e for e in found), found)
            self.assertTrue(any("embed file not found: gone.html" in e for e in found), found)
            self.assertTrue(any("image file not found: gone.png" in e for e in found), found)

    def test_long_prose_without_a_visual_warns(self):
        page = viz.render_page("---\ntitle: T\n---\n\n" + "word " * 200 + "\n")
        self.assertTrue(any("no diagram" in str(issue) for issue in page.issues if issue.level == "warning"))

    def test_safe_relative(self):
        self.assertEqual(viz.safe_relative("a/./b.png"), "a/b.png")
        for bad in ("../a", "/etc/passwd", "a/../../b", ".viz/token", "a\\b", ""):
            self.assertIsNone(viz.safe_relative(bad), bad)


class ServerTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name).resolve()
        (self.root / "demo").mkdir()
        (self.root / "demo" / "page.md").write_text(PAGE)
        (self.root / "demo" / "notes.txt").write_text("hello")
        self.httpd = viz.VizServer(("127.0.0.1", 0), self.root, "tok")
        self.base = f"http://127.0.0.1:{self.httpd.server_address[1]}"
        threading.Thread(target=self.httpd.serve_forever, daemon=True).start()

    def tearDown(self):
        self.httpd.closing.set()
        self.httpd.shutdown()
        self.httpd.server_close()
        self.tmp.cleanup()

    def call(self, path, method="GET", body=None, headers=None):
        request = Request(self.base + path, data=body, method=method, headers=headers or {})
        try:
            with urlopen(request, timeout=5) as response:
                return response.status, response.read()
        except HTTPError as error:
            return error.code, error.read()

    def test_token_gates_everything(self):
        self.assertEqual(self.call("/")[0], 404)
        self.assertEqual(self.call("/a/demo/")[0], 404)
        self.assertEqual(self.call("/wrong/a/demo/")[0], 404)
        self.assertEqual(self.call("/tok/healthz")[0], 200)

    def test_access_log_omits_request_path(self):
        with patch.object(viz.Handler, "log_message") as log:
            self.assertEqual(self.call("/tok/a/demo/")[0], 200)
            self.assertEqual(self.call("/tok/a/nope/")[0], 404)
        self.assertEqual([args[0] % args[1:] for args, _ in log.call_args_list], ["GET 200", "GET 404"])

    def test_index_and_page(self):
        status, body = self.call("/tok/")
        self.assertEqual(status, 200)
        self.assertIn(b'href="a/demo/"', body)
        status, body = self.call("/tok/a/demo/")
        self.assertEqual(status, 200)
        self.assertIn(b"<h1>Demo</h1>", body)
        self.assertIn(f"../../static/{self.httpd.version}/web/page.js".encode(), body)
        self.assertEqual(self.call("/tok/a/nope/")[0], 404)

    def test_static_and_page_files(self):
        self.assertEqual(self.call(f"/tok/static/{self.httpd.version}/web/page.css")[0], 200)
        self.assertEqual(self.call(f"/tok/static/{self.httpd.version}/../scripts/viz.py")[0], 404)
        self.assertEqual(self.call("/tok/a/demo/files/notes.txt"), (200, b"hello"))
        self.assertEqual(self.call("/tok/a/demo/files/../../.viz/token")[0], 404)
        self.assertEqual(self.call("/tok/a/demo/files/%2e%2e/demo/page.md")[0], 404)

    def test_scene_write_is_limited_to_declared_scenes(self):
        scene = json.dumps({"type": "excalidraw", "elements": [{"id": "a"}]}).encode()
        status, body = self.call("/tok/a/demo/files/arch.excalidraw", "PUT", scene)
        self.assertEqual(status, 200)
        saved = json.loads((self.root / "demo" / "arch.excalidraw").read_text())
        self.assertEqual(saved["elements"], [{"id": "a"}])
        self.assertEqual(len(json.loads(body)["sha256"]), 64)
        self.assertEqual(self.call("/tok/a/demo/files/other.excalidraw", "PUT", scene)[0], 403)
        self.assertEqual(self.call("/tok/a/demo/files/page.md", "PUT", scene)[0], 403)
        self.assertEqual(self.call("/tok/a/demo/files/arch.excalidraw", "PUT", b"[1]")[0], 400)
        self.assertEqual(self.call("/a/demo/files/arch.excalidraw", "PUT", scene)[0], 404)

    def test_seed_cannot_replace_a_scene_saved_since_render(self):
        def seed(elements):
            data = json.dumps({"type": "excalidraw", "elements": elements}).encode()
            return self.call("/tok/a/demo/files/arch.excalidraw", "PUT", data, {"If-None-Match": "*"})[0]

        self.assertEqual(seed([{"id": "owner"}]), 200)
        target = self.root / "demo" / "arch.excalidraw"
        saved = target.read_bytes()
        self.assertEqual(seed([]), 412)
        self.assertEqual(target.read_bytes(), saved)

    def test_browser_report_is_stored_for_status(self):
        report = json.dumps({"figures": 2, "errors": [{"figure": "fig-1", "kind": "Mermaid diagram", "message": "bad"}]}).encode()
        self.assertEqual(self.call("/tok/a/demo/report", "POST", report)[0], 200)
        stored = json.loads((self.root / ".viz" / "reports" / "demo.json").read_text())
        self.assertEqual((stored["figures"], stored["errors"][0]["message"]), (2, "bad"))
        self.assertEqual(self.call("/tok/a/demo/report", "POST", b"nope")[0], 400)
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(viz.main(["--root", str(self.root), "status", "demo"]), 1)
        self.assertTrue(json.loads(output.getvalue())["browser"]["untrusted"])

    def test_events_announce_a_changed_file(self):
        stream = urlopen(self.base + "/tok/a/demo/events", timeout=10)
        self.assertTrue(stream.readline().startswith(b": ready"))
        (self.root / "demo" / "notes.txt").write_text("changed")
        seen = b""
        while b"data:" not in seen:
            seen += stream.readline()
        stream.close()
        self.assertIn(b"event: change", seen)
        self.assertIn(b'"notes.txt"', seen)


class CliTests(unittest.TestCase):
    def test_serve_checks_exposure_before_reuse_or_restart(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(viz, "read_server") as read, \
                patch.object(viz, "terminate") as stop, patch.object(viz.subprocess, "Popen") as start:
            server = dict(root=tmp, version=viz.asset_version(), pid=42, port=1234,
                          hosts=["localhost"], bind="127.0.0.1", prefix="/fixture-token")
            local = ["--root", tmp, "serve", "--bind", "127.0.0.1", "--port", "0"]
            for prefix, bind, flags, expected in (
                ("", "127.0.0.1", [], 1),
                (server["prefix"], "0.0.0.0", [], 1),
                (server["prefix"], "127.0.0.1", ["--no-token"], 1),
                ("", "127.0.0.1", ["--no-token"], 0),
                (server["prefix"], "127.0.0.1", [], 0),
            ):
                read.return_value = dict(server, prefix=prefix, bind=bind)
                with self.subTest(prefix=prefix, bind=bind, flags=flags), redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(viz.main(local + flags), expected)
                    if expected:
                        self.assertEqual(output.getvalue(), "")
                    else:
                        self.assertTrue(json.loads(output.getvalue().splitlines()[0])["reused"])
            stop.assert_not_called()
            start.assert_not_called()
            read.side_effect = [dict(server, prefix=""), server]
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(viz.main(local + ["--restart"]), 0)
            stop.assert_called_once_with(42)
            self.assertNotIn("--no-token", start.call_args.args[0])
            self.assertFalse(json.loads(output.getvalue().splitlines()[0])["reused"])

    def test_unverified_server_blocks_all_lifecycle_commands(self):
        with (tempfile.TemporaryDirectory() as tmp, patch.object(viz, "pid_alive", return_value=True) as alive,
              patch.object(viz, "terminate") as stop, patch.object(viz.subprocess, "Popen") as start,
              patch.object(viz, "build_opener") as probe, patch.object(viz, "run_foreground") as foreground):
            root = Path(tmp).resolve()
            state = viz.state_dir(root) / "server.json"
            state.parent.mkdir()
            record = json.dumps(dict(root=str(root), pid=42, port=1234, hosts=["localhost"],
                                     bind="0.0.0.0", prefix="/fixture-token"))
            probe.return_value.open.side_effect = TimeoutError
            for command in (["serve"], ["serve", "--restart"], ["serve", "--foreground"], ["stop"], ["status"]):
                with self.subTest(command=command), redirect_stderr(io.StringIO()), redirect_stdout(io.StringIO()) as out:
                    state.write_text(record)
                    self.assertEqual(viz.main(["--root", tmp, *command]), 1)
                    self.assertEqual(state.read_text(), record)
                    self.assertFalse(out.getvalue())
            self.assertEqual(probe.return_value.open.call_count, 5)
            probe.return_value.open.side_effect = None
            probe.return_value.open.return_value = io.BytesIO(b'{"ok":true,"root":"other","version":"old"}')
            with self.assertRaises(viz.UnverifiedServer):
                viz.read_server(root)
            for raw in ("{", "null", '{"pid":-1}', '{"pid":42}'):
                state.write_text(raw)
                with self.assertRaises(viz.UnverifiedServer):
                    viz.read_server(root)
            stop.assert_not_called()
            start.assert_not_called()
            foreground.assert_not_called()
            state.write_text(record)
            alive.return_value = False
            self.assertIsNone(viz.read_server(root))

    def test_bearer_files_are_private_before_publication(self):
        modes = {}
        replace = os.replace

        def publish(source, target):
            modes[target.name] = Path(source).stat().st_mode & 0o777
            replace(source, target)

        with (tempfile.TemporaryDirectory() as tmp, patch.object(viz, "VizServer") as server,
              patch.object(viz.signal, "signal"), patch.object(viz.os, "replace", side_effect=publish)):
            server.return_value.server_address = ("127.0.0.1", 1234)
            server.return_value.prefix = "/fixture-token"
            self.assertEqual(viz.main(["--root", tmp, "serve", "--foreground", "--bind", "127.0.0.1"]), 0)
            self.assertEqual(modes, {"token": 0o600, "server.json": 0o600})
            for name in modes:
                self.assertEqual((viz.state_dir(Path(tmp)) / name).stat().st_mode & 0o777, 0o600)

    def test_empty_token_does_not_disable_access_control(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(viz, "VizServer") as server:
            state = viz.state_dir(Path(tmp))
            state.mkdir()
            (state / "token").write_text("")
            self.assertEqual(viz.main(["--root", tmp, "serve", "--foreground"]), 1)
            server.assert_not_called()

    def test_new_then_check(self):
        with tempfile.TemporaryDirectory() as tmp:
            self.assertEqual(viz.main(["--root", tmp, "new", "my-page", "--title", "My page"]), 0)
            self.assertIn("title: My page", (Path(tmp) / "my-page" / "page.md").read_text())
            self.assertEqual(viz.main(["--root", tmp, "check", "my-page"]), 0)
            self.assertEqual(viz.main(["--root", tmp, "new", "my-page"]), 2)
            self.assertEqual(viz.main(["--root", tmp, "new", "Bad Slug"]), 2)
            self.assertEqual(viz.main(["--root", tmp, "check", "absent"]), 2)


if __name__ == "__main__":
    unittest.main(verbosity=1)
