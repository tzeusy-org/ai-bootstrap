#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Local artifact pages: write a Markdown page, get a designed web page.

Deterministic, stdlib-only. The site (layout, styles, scripts, diagram
libraries) is a fixed template under ../assets; a page is one Markdown file
plus the files it references. Nothing is designed per use.

Subcommands
  new    <slug> --title T   scaffold <root>/<slug>/page.md from the template
  check  <slug|path>        validate a page without a browser; exit 1 on errors
  serve  [slug]             start (or reuse) the background server; print the URL
  status [slug]             server state, and what the browser reported for a page
  stop                      stop the background server

Layout
  <root>/<slug>/page.md     the page; files beside it are served at files/<path>
  <root>/.viz/              server.json, server.log, token, reports/<slug>.json

<root> is --root, else $VIZ_ROOT, else ~/.tmp/viz. One server serves every
page under the root, on 0.0.0.0 by default, behind an unguessable path token
(the token is stable across restarts, so links keep working). The page
reloads itself when its files change. An excalidraw block is an editor: what
the reader draws is written back to the .excalidraw file beside the page.
"""

from __future__ import annotations

import argparse
import gzip
import hashlib
import html
import ipaddress
import json
import mimetypes
import os
import re
import secrets
import signal
import socket
import subprocess
import sys
import tempfile
import threading
import time
from dataclasses import dataclass, field
from datetime import datetime, timezone
from http.client import HTTPException
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from string import Template
from typing import Any
from urllib.parse import quote, unquote, urlsplit
from urllib.request import ProxyHandler, build_opener

SKILL_DIR = Path(__file__).resolve().parent.parent
ASSETS = SKILL_DIR / "assets"
DEFAULT_ROOT = Path("~/.tmp/viz")
DEFAULT_PORT = 8787
TOKEN_RE = re.compile(r"[A-Za-z0-9_-]{12,}")
SLUG_RE = re.compile(r"^[a-z0-9][a-z0-9-]{0,63}$")
MAX_SCENE_BYTES = 8 * 1024 * 1024
MAX_REPORT_BYTES = 64 * 1024
FRONTMATTER_KEYS = {"title", "summary"}
MERMAID_TYPES = (
    "flowchart", "graph", "sequenceDiagram", "classDiagram", "stateDiagram", "erDiagram", "journey",
    "gantt", "pie", "quadrantChart", "requirementDiagram", "gitGraph", "C4", "mindmap", "timeline",
    "sankey", "xychart", "block", "packet", "kanban", "architecture", "radar", "treemap", "zenuml",
    "swimlane", "venn", "ishikawa", "treeView",
)
CALLOUTS = {"note": "Note", "tip": "Tip", "important": "Important", "warning": "Warning", "caution": "Caution"}


def esc(text: str) -> str:
    return html.escape(text, quote=True)


def now_iso() -> str:
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def atomic_write(path: Path, data: bytes, *, create_only: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_name(f".{path.name}.{os.getpid()}.{threading.get_ident()}.tmp")
    tmp.write_bytes(data)
    if create_only:
        try:
            os.link(tmp, path)  # publish only if no other writer got there first
        finally:
            tmp.unlink()
    else:
        os.replace(tmp, path)


# ── page model ────────────────────────────────────────────────────────────────


@dataclass
class Issue:
    level: str  # "error" | "warning"
    line: int
    message: str

    def __str__(self) -> str:
        return f"{self.level.upper()} line {self.line}: {self.message}"


@dataclass
class Page:
    """A rendered page: HTML body plus what the server and `check` need to know."""

    title: str = ""
    summary: str = ""
    body: str = ""
    toc: list[tuple[int, str, str]] = field(default_factory=list)  # level, id, text
    issues: list[Issue] = field(default_factory=list)
    scenes: set[str] = field(default_factory=set)  # .excalidraw paths the page may write
    visuals: int = 0
    words: int = 0

    def error(self, line: int, message: str) -> None:
        self.issues.append(Issue("error", line, message))

    def warn(self, line: int, message: str) -> None:
        self.issues.append(Issue("warning", line, message))


def safe_relative(ref: str) -> str | None:
    """`ref` as a normalized page-relative path, or None when it escapes the page directory."""
    if not ref or ref.startswith(("/", "\\")) or "\\" in ref or "\x00" in ref:
        return None
    parts: list[str] = []
    for part in ref.split("/"):
        if part in ("", "."):
            continue
        if part == ".." or part.startswith("."):
            return None
        parts.append(part)
    return "/".join(parts) or None


def split_frontmatter(text: str) -> tuple[dict[str, str], list[str], int]:
    """Frontmatter values, body lines, and the 1-based line number the body starts on."""
    lines = text.split("\n")
    meta: dict[str, str] = {}
    if not lines or lines[0].strip() != "---":
        return meta, lines, 1
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            return meta, lines[index + 1 :], index + 2
        key, sep, value = lines[index].partition(":")
        if sep:
            meta[key.strip()] = value.strip().strip("\"'")
    return {}, lines, 1  # unterminated: treat the whole file as body


# ── markdown ──────────────────────────────────────────────────────────────────

INLINE_CODE = re.compile(r"`([^`\n]+)`")
IMAGE = re.compile(r'!\[([^\]]*)\]\(([^)\s]+)(?:\s+"([^"]*)")?\)')
LINK = re.compile(r"\[([^\]]+)\]\(([^)\s]+)\)")
BOLD = re.compile(r"\*\*(?=\S)(.+?)(?<=\S)\*\*")
ITALIC = re.compile(r"(?<![\w*])\*(?=[^\s*])(.+?)(?<=[^\s*])\*(?![\w*])")
STRIKE = re.compile(r"~~(?=\S)(.+?)(?<=\S)~~")
LIST_ITEM = re.compile(r"^(\s*)([-*+]|\d{1,9}[.)])\s+(.*)$")
HEADING = re.compile(r"^(#{1,4})\s+(.*?)\s*#*\s*$")
FENCE = re.compile(r"^(\s*)(`{3,}|~{3,})\s*([\w+-]*)\s*(.*)$")
TABLE_RULE = re.compile(r"^\s*\|?\s*:?-{2,}:?\s*(\|\s*:?-{2,}:?\s*)*\|?\s*$")
RULE = re.compile(r"^\s*([-*_])(\s*\1){2,}\s*$")
CALLOUT = re.compile(r"^\[!(\w+)\]\s*(.*)$")
HTML_BLOCK = re.compile(r"^<(/?[a-zA-Z][\w-]*|!--)")
SAFE_URL = re.compile(r"^(https?:|mailto:|#|/|\.\./)", re.I)


def page_url(ref: str) -> str | None:
    """Resolve a link or image target: absolute and site links pass, the rest are page files."""
    ref = html.unescape(ref)
    if SAFE_URL.match(ref):
        return esc(ref)
    if re.match(r"^[a-zA-Z][\w+.-]*:", ref):
        return None  # javascript:, data:, and other schemes
    path, _, fragment = ref.partition("#")
    rel = safe_relative(path)
    if rel is None:
        return None
    return esc("files/" + quote(rel) + (f"#{fragment}" if fragment else ""))


def inline(text: str, page: Page | None = None, line: int = 0) -> str:
    stash: list[str] = []

    def keep(fragment: str) -> str:
        stash.append(fragment)
        return f"\x00{len(stash) - 1}\x00"

    def image(match: re.Match[str]) -> str:
        url = page_url(match[2])
        if url is None:
            if page:
                page.error(line, f"image target not allowed: {html.unescape(match[2])}")
            return keep(esc(html.unescape(match[0])))
        title = f' title="{match[3]}"' if match[3] else ""
        alt = match[1].replace('"', "&quot;")
        return keep(f'<img src="{url}" alt="{alt}"{title} loading="lazy">')

    def link(match: re.Match[str]) -> str:
        url = page_url(match[2])
        if url is None:
            if page:
                page.error(line, f"link target not allowed: {html.unescape(match[2])}")
            return match[1]
        external = ' target="_blank" rel="noopener"' if url.startswith("http") else ""
        return keep(f'<a href="{url}"{external}>') + match[1] + keep("</a>")

    text = INLINE_CODE.sub(lambda m: keep(f"<code>{esc(m[1])}</code>"), text)
    text = html.escape(text, quote=False)
    text = IMAGE.sub(image, text)
    text = LINK.sub(link, text)
    text = BOLD.sub(r"<strong>\1</strong>", text)
    text = ITALIC.sub(r"<em>\1</em>", text)
    text = STRIKE.sub(r"<del>\1</del>", text)
    return re.sub(r"\x00(\d+)\x00", lambda m: stash[int(m[1])], text)


def plain(text: str) -> str:
    return re.sub(r"<[^>]+>", "", inline(text))


def slugify(text: str, taken: set[str]) -> str:
    base = re.sub(r"[^a-z0-9]+", "-", html.unescape(text).lower()).strip("-") or "section"
    candidate, n = base, 2
    while candidate in taken:
        candidate, n = f"{base}-{n}", n + 1
    taken.add(candidate)
    return candidate


def header_and_body(lines: list[str]) -> tuple[dict[str, str], str]:
    """A block's `key: value` header lines, then everything after a `---` line."""
    header: dict[str, str] = {}
    for index, raw in enumerate(lines):
        if raw.strip() == "---":
            return header, "\n".join(lines[index + 1 :]).strip("\n")
        key, sep, value = raw.partition(":")
        if sep and key.strip():
            header[key.strip().lower()] = value.strip()
    return header, ""


class Renderer:
    def __init__(self, page: Page, directory: Path | None, first_line: int):
        self.page = page
        self.dir = directory
        self.first_line = first_line
        self.ids: set[str] = set()
        self.figure = 0

    # -- blocks the template knows how to draw --------------------------------

    def figure_open(self, kind: str, attrs: str = "") -> str:
        self.figure += 1
        self.page.visuals += 1
        return f'<figure class="fig fig-{kind}" id="fig-{self.figure}" data-kind="{kind}"{attrs}>'

    @staticmethod
    def caption(text: str) -> str:
        return f"<figcaption>{inline(text)}</figcaption>" if text else ""

    def block_mermaid(self, lines: list[str], line: int, _args: str) -> str:
        caption = ""
        kept: list[str] = []
        for raw in lines:
            match = re.match(r"^\s*%%\s*caption:\s*(.+)$", raw)
            if match and not caption:
                caption = match[1].strip()
            else:
                kept.append(raw)
        source = "\n".join(kept).strip("\n")
        first = next((s.strip() for s in kept if s.strip() and not s.strip().startswith("%%")), "")
        if not first:
            self.page.error(line, "mermaid block is empty")
        elif first != "---" and not first.startswith(MERMAID_TYPES):
            self.page.warn(line, f"mermaid block starts with {first.split()[0]!r}, not a known diagram type")
        return (
            self.figure_open("mermaid")
            + f'<div class="fig-body"><pre class="mermaid-src">{esc(source)}</pre></div>'
            + self.caption(caption)
            + "</figure>"
        )

    def block_excalidraw(self, lines: list[str], line: int, _args: str) -> str:
        header, seed = header_and_body(lines)
        for key in header.keys() - {"file", "height", "caption"}:
            self.page.error(line, f"excalidraw block: unknown key {key!r} (file, height, caption)")
        rel = safe_relative(header.get("file", ""))
        if rel is None or not rel.endswith(".excalidraw"):
            self.page.error(line, "excalidraw block needs `file: <name>.excalidraw`, a path beside the page")
            return ""
        height = header.get("height", "480")
        if not height.isdigit() or not 160 <= int(height) <= 2000:
            self.page.error(line, "excalidraw block: height must be a number of pixels from 160 to 2000")
            height = "480"
        if rel in self.page.scenes:
            self.page.error(line, f"excalidraw file {rel} is used by more than one block")
        self.page.scenes.add(rel)
        if self.dir is not None:
            target = self.dir / rel
            if target.exists():
                try:
                    scene = json.loads(target.read_text(encoding="utf-8"))
                    if not isinstance(scene, dict) or not isinstance(scene.get("elements"), list):
                        raise ValueError("no `elements` list")
                except (ValueError, OSError) as exc:
                    self.page.error(line, f"{rel} is not an Excalidraw scene: {exc}")
            elif not seed:
                self.page.warn(line, f"{rel} does not exist and the block has no Mermaid seed: it opens as a blank canvas")
        seed_html = f'<pre class="seed" hidden>{esc(seed)}</pre>' if seed else ""
        missing = " data-missing" if self.dir is not None and not (self.dir / rel).exists() else ""
        return (
            self.figure_open("excalidraw", f' data-file="{esc(rel)}"{missing} style="--fig-h:{height}px"')
            + f'<div class="fig-body"><p class="fig-wait">Loading diagram…</p>{seed_html}</div>'
            + self.caption(header.get("caption", ""))
            + "</figure>"
        )

    def block_embed(self, lines: list[str], line: int, _args: str) -> str:
        header, _ = header_and_body(lines)
        for key in header.keys() - {"file", "height", "caption"}:
            self.page.error(line, f"embed block: unknown key {key!r} (file, height, caption)")
        rel = safe_relative(header.get("file", ""))
        if rel is None or not rel.endswith((".html", ".svg")):
            self.page.error(line, "embed block needs `file: <name>.html` or `.svg`, a path beside the page")
            return ""
        if self.dir is not None and not (self.dir / rel).is_file():
            self.page.error(line, f"embed file not found: {rel}")
        height = header.get("height", "420")
        if not height.isdigit() or not 80 <= int(height) <= 2000:
            self.page.error(line, "embed block: height must be a number of pixels from 80 to 2000")
            height = "420"
        title = esc(header.get("caption", "") or rel)
        return (
            self.figure_open("embed", f' style="--fig-h:{height}px"')
            + f'<div class="fig-body"><iframe src="files/{esc(quote(rel))}" title="{title}" '
            + 'sandbox="allow-scripts" loading="lazy"></iframe></div>'
            + self.caption(header.get("caption", ""))
            + "</figure>"
        )

    def block_stats(self, lines: list[str], line: int, _args: str) -> str:
        tiles: list[str] = []
        for raw in lines:
            if not raw.strip():
                continue
            cells = [cell.strip() for cell in raw.split("|")]
            if len(cells) < 2 or not cells[0] or not cells[1]:
                self.page.error(line, f"stats line needs `value | label | optional note`: {raw.strip()!r}")
                continue
            note = f'<span class="stat-note">{inline(cells[2])}</span>' if len(cells) > 2 and cells[2] else ""
            tiles.append(
                f'<div class="stat"><span class="stat-value">{inline(cells[0])}</span>'
                f'<span class="stat-label">{inline(cells[1])}</span>{note}</div>'
            )
        if not tiles:
            self.page.error(line, "stats block is empty")
        self.page.visuals += 1
        return f'<div class="stats">{"".join(tiles)}</div>'

    BLOCKS = {"mermaid": block_mermaid, "excalidraw": block_excalidraw, "embed": block_embed, "stats": block_stats}

    # -- markdown -------------------------------------------------------------

    def code(self, lines: list[str], lang: str) -> str:
        label = f'<span class="code-lang">{esc(lang)}</span>' if lang else ""
        body = esc("\n".join(lines))
        return f'<div class="code">{label}<pre><code>{body}</code></pre></div>'

    def list_at(self, lines: list[str], i: int, base: int) -> tuple[str, int]:
        first = LIST_ITEM.match(lines[i])
        assert first is not None
        ordered = first[2][0].isdigit()
        items: list[str] = []
        while i < len(lines):
            match = LIST_ITEM.match(lines[i])
            if not match:
                if lines[i].strip():
                    break
                nxt = i + 1  # a blank line continues the list only when another item follows
                while nxt < len(lines) and not lines[nxt].strip():
                    nxt += 1
                follow = LIST_ITEM.match(lines[nxt]) if nxt < len(lines) else None
                if not follow or len(follow[1]) < base:
                    break
                i = nxt
                continue
            indent = len(match[1])
            if indent < base or (indent == base and match[2][0].isdigit() != ordered):
                break  # dedent, or a bullet list meeting a numbered one: a new list
            if indent > base and items:
                nested, i = self.list_at(lines, i, indent)
                items[-1] += nested
                continue
            text = [match[3]]
            i += 1
            while i < len(lines) and lines[i].strip() and not LIST_ITEM.match(lines[i]) and lines[i].startswith(" "):
                text.append(lines[i].strip())
                i += 1
            body = " ".join(text)
            task = re.match(r"^\[([ xX])\]\s+(.*)$", body)
            if task:
                box = "checked " if task[1] != " " else ""
                items.append(f'<input type="checkbox" disabled {box}aria-hidden="true"> {inline(task[2], self.page)}')
            else:
                items.append(inline(body, self.page))
        tag = "ol" if ordered else "ul"
        return f"<{tag}>" + "".join(f"<li>{item}</li>" for item in items) + f"</{tag}>", i

    def table(self, rows: list[str]) -> str:
        def cells(row: str) -> list[str]:
            return [cell.strip() for cell in re.split(r"(?<!\\)\|", row.strip().strip("|"))]

        aligns = []
        for cell in cells(rows[1]):
            aligns.append("center" if cell.startswith(":") and cell.endswith(":") else "right" if cell.endswith(":") else "")
        def row_html(row: str, tag: str) -> str:
            out = []
            for index, cell in enumerate(cells(row)):
                align = aligns[index] if index < len(aligns) else ""
                attr = f' class="a-{align}"' if align else ""
                out.append(f"<{tag}{attr}>{inline(cell.replace(chr(92) + '|', '|'), self.page)}</{tag}>")
            return "<tr>" + "".join(out) + "</tr>"

        head = row_html(rows[0], "th")
        body = "".join(row_html(row, "td") for row in rows[2:])
        return f'<div class="table-wrap"><table><thead>{head}</thead><tbody>{body}</tbody></table></div>'

    def render(self, lines: list[str], offset: int = 0, nested: bool = False) -> str:
        out: list[str] = []
        i = 0
        while i < len(lines):
            raw = lines[i]
            line_no = self.first_line + offset + i
            if not raw.strip():
                i += 1
                continue
            fence = FENCE.match(raw)
            if fence:
                marker, lang, args = fence[2], fence[3].lower(), fence[4]
                end = i + 1
                while end < len(lines) and not re.match(rf"^\s*{re.escape(marker[0])}{{{len(marker)},}}\s*$", lines[end]):
                    end += 1
                if end >= len(lines):
                    self.page.error(line_no, "code fence is never closed")
                inner = lines[i + 1 : end]
                handler = self.BLOCKS.get(lang)
                out.append(handler(self, inner, line_no, args) if handler else self.code(inner, fence[3]))
                i = end + 1
                continue
            heading = HEADING.match(raw)
            if heading:
                level = len(heading[1])
                if level == 1:
                    self.page.warn(line_no, "`#` heading in the body: the page title comes from frontmatter; use `##`")
                    level = 2
                text = inline(heading[2], self.page, line_no)
                anchor = slugify(re.sub(r"<[^>]+>", "", text), self.ids)
                if level <= 3 and not nested:
                    self.page.toc.append((level, anchor, re.sub(r"<[^>]+>", "", text)))
                out.append(f'<h{level} id="{anchor}" tabindex="-1">{text}</h{level}>')
                i += 1
                continue
            if RULE.match(raw):
                out.append("<hr>")
                i += 1
                continue
            if raw.lstrip().startswith(">"):
                end = i
                while end < len(lines) and lines[end].lstrip().startswith(">"):
                    end += 1
                inner = [re.sub(r"^\s*>\s?", "", item) for item in lines[i:end]]
                callout = CALLOUT.match(inner[0].strip()) if inner else None
                if callout and callout[1].lower() in CALLOUTS:
                    kind = callout[1].lower()
                    title = inline(callout[2], self.page, line_no) if callout[2] else CALLOUTS[kind]
                    body = self.render(inner[1:], offset + i + 1, nested=True)
                    out.append(f'<aside class="callout callout-{kind}"><p class="callout-title">{title}</p>{body}</aside>')
                else:
                    out.append(f"<blockquote>{self.render(inner, offset + i, nested=True)}</blockquote>")
                i = end
                continue
            if LIST_ITEM.match(raw):
                rendered, i = self.list_at(lines, i, len(LIST_ITEM.match(raw)[1]))  # type: ignore[index]
                out.append(rendered)
                continue
            if "|" in raw and i + 1 < len(lines) and TABLE_RULE.match(lines[i + 1]) and "-" in lines[i + 1]:
                end = i + 2
                while end < len(lines) and lines[end].strip() and "|" in lines[end]:
                    end += 1
                out.append(self.table(lines[i:end]))
                i = end
                continue
            if HTML_BLOCK.match(raw):
                end = i
                while end < len(lines) and lines[end].strip():
                    end += 1
                out.append("\n".join(lines[i:end]))
                i = end
                continue
            end = i
            while end < len(lines) and lines[end].strip() and not self.starts_block(lines, end):
                end += 1
            end = max(end, i + 1)
            text = " ".join(item.strip() for item in lines[i:end])
            self.page.words += len(text.split())
            rendered = inline(text, self.page, line_no)
            lone_image = re.fullmatch(r'<img src="[^"]*" alt="([^"]*)"(?: title="([^"]*)")? loading="lazy">', rendered)
            if lone_image:
                self.page.visuals += 1
                caption = self.caption(html.unescape(lone_image[2])) if lone_image[2] else ""
                out.append(f'<figure class="fig fig-image" data-kind="image"><div class="fig-body">{rendered}</div>{caption}</figure>')
            else:
                out.append(f"<p>{rendered}</p>")
            i = end
        return "\n".join(out)

    @staticmethod
    def starts_block(lines: list[str], i: int) -> bool:
        raw = lines[i]
        return bool(
            FENCE.match(raw) or HEADING.match(raw) or RULE.match(raw) or raw.lstrip().startswith(">") or LIST_ITEM.match(raw)
        )


def render_page(text: str, directory: Path | None = None) -> Page:
    """Parse and render a page. `directory` enables checks against files on disk."""
    page = Page()
    meta, body, first_line = split_frontmatter(text.replace("\r\n", "\n"))
    for key in meta.keys() - FRONTMATTER_KEYS:
        page.warn(1, f"frontmatter key {key!r} is ignored (known: {', '.join(sorted(FRONTMATTER_KEYS))})")
    page.title = meta.get("title", "")
    page.summary = meta.get("summary", "")
    if not page.title:
        page.error(1, "frontmatter needs a `title:`")
    page.body = Renderer(page, directory, first_line).render(body)
    if directory is not None:
        for match in re.finditer(r'<img src="files/([^"#]+)', page.body):
            if not (directory / unquote(html.unescape(match[1]))).is_file():
                page.error(0, f"image file not found: {unquote(html.unescape(match[1]))}")
    if page.words > 150 and page.visuals == 0:
        page.warn(0, f"{page.words} words and no diagram, figure, or stats block: lead with a visual (see the skill's form table)")
    return page


# ── html ──────────────────────────────────────────────────────────────────────


def asset_version() -> str:
    digest = hashlib.sha256()
    for path in sorted([*ASSETS.rglob("*"), Path(__file__)]):
        if path.is_file():
            stat = path.stat()
            digest.update(f"{path.relative_to(SKILL_DIR)}:{stat.st_size}:{stat.st_mtime_ns}".encode())
    return digest.hexdigest()[:12]


def template(name: str) -> Template:
    return Template((ASSETS / "web" / name).read_text(encoding="utf-8"))


def toc_html(page: Page) -> str:
    if len(page.toc) < 2:
        return ""
    items = "".join(f'<li class="toc-l{level}"><a href="#{anchor}">{esc(text)}</a></li>' for level, anchor, text in page.toc)
    return f'<nav class="toc" aria-label="On this page"><p class="toc-title">On this page</p><ol>{items}</ol></nav>'


def page_html(slug: str, text: str, directory: Path, version: str, updated: float) -> str:
    page = render_page(text, directory)
    errors = [issue for issue in page.issues if issue.level == "error"]
    banner = ""
    if errors:
        rows = "".join(f"<li>{esc(str(issue))}</li>" for issue in errors)
        banner = f'<aside class="callout callout-caution" role="alert"><p class="callout-title">This page has {len(errors)} source error{"s" if len(errors) != 1 else ""}</p><ul>{rows}</ul></aside>'
    stamp = datetime.fromtimestamp(updated, timezone.utc).isoformat(timespec="seconds")
    toc = toc_html(page)
    return template("page.html").substitute(
        title=esc(page.title or slug),
        summary=f'<p class="lede">{inline(page.summary)}</p>' if page.summary else "",
        slug=esc(slug),
        static=f"../../static/{version}",
        home="../../",
        updated=stamp,
        toc=toc,
        layout="has-toc" if toc else "no-toc",
        banner=banner,
        body=page.body,
        source=esc(str(directory / "page.md")),
    )


def list_pages(root: Path) -> list[dict[str, Any]]:
    pages = []
    for source in root.glob("*/page.md"):
        slug = source.parent.name
        if not SLUG_RE.match(slug):
            continue
        meta, _, _ = split_frontmatter(source.read_text(encoding="utf-8", errors="replace"))
        updated = max((p.stat().st_mtime for p in source.parent.rglob("*") if p.is_file()), default=source.stat().st_mtime)
        pages.append({"slug": slug, "title": meta.get("title") or slug, "summary": meta.get("summary", ""), "updated": updated})
    return sorted(pages, key=lambda item: item["updated"], reverse=True)


def index_html(root: Path, version: str) -> str:
    rows = []
    for item in list_pages(root):
        stamp = datetime.fromtimestamp(item["updated"], timezone.utc).isoformat(timespec="seconds")
        summary = f'<span class="row-summary">{inline(item["summary"])}</span>' if item["summary"] else ""
        rows.append(
            f'<li><a class="row" href="a/{item["slug"]}/"><span class="row-title">{esc(item["title"])}</span>{summary}'
            f'<span class="row-meta"><code>{item["slug"]}</code> · <time datetime="{stamp}">{stamp}</time></span></a></li>'
        )
    listing = f'<ul class="rows" id="rows">{"".join(rows)}</ul>' if rows else (
        '<p class="empty">No pages yet. Create one with <code>viz.py new &lt;slug&gt; --title "…"</code>, '
        f"then write <code>{esc(str(root))}/&lt;slug&gt;/page.md</code>.</p>"
    )
    return template("index.html").substitute(static=f"static/{version}", count=len(rows), listing=listing, root=esc(str(root)))


# ── server ────────────────────────────────────────────────────────────────────

GZIP_TYPES = ("text/", "application/javascript", "application/json", "image/svg+xml")


def tree_signature(directory: Path) -> dict[str, tuple[int, int]]:
    signature = {}
    for path in directory.rglob("*"):
        if path.is_file() and not any(part.startswith(".") for part in path.relative_to(directory).parts):
            stat = path.stat()
            signature[str(path.relative_to(directory))] = (stat.st_mtime_ns, stat.st_size)
    return signature


class VizServer(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = True

    def __init__(self, bind: tuple[str, int], root: Path, token: str):
        super().__init__(bind, Handler)
        self.root = root
        self.prefix = f"/{token}" if token else ""
        self.version = asset_version()
        self.closing = threading.Event()
        self.gz_cache: dict[tuple[str, int], bytes] = {}

    def page_dir(self, slug: str) -> Path | None:
        if not SLUG_RE.match(slug):
            return None
        directory = self.root / slug
        return directory if (directory / "page.md").is_file() else None


class Handler(BaseHTTPRequestHandler):
    server: VizServer
    protocol_version = "HTTP/1.1"

    def log_request(self, code: int | str = "-", size: int | str = "-") -> None:
        # The request target includes a bearer token. Omit it even on errors.
        method = self.command if self.command in ("GET", "PUT", "POST", "HEAD") else "OTHER"
        self.log_message("%s %s", method, code)

    def log_error(self, fmt: str, *args: Any) -> None:
        # BaseHTTPRequestHandler may include the raw request line in diagnostics.
        pass

    def log_message(self, fmt: str, *args: Any) -> None:
        sys.stderr.write(f"{fmt % args}\n")

    # -- responses ------------------------------------------------------------

    def send(self, status: int, body: bytes, content_type: str, *, cache: str = "no-store") -> None:
        if len(body) > 1024 and content_type.startswith(GZIP_TYPES) and "gzip" in self.headers.get("Accept-Encoding", ""):
            key = (hashlib.sha1(body).hexdigest(), len(body))
            if key not in self.server.gz_cache:
                self.server.gz_cache[key] = gzip.compress(body, 6)
            body = self.server.gz_cache[key]
            encoding = "gzip"
        else:
            encoding = ""
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", cache)
        self.send_header("X-Content-Type-Options", "nosniff")
        if encoding:
            self.send_header("Content-Encoding", encoding)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_json(self, status: int, payload: Any) -> None:
        self.send(status, json.dumps(payload).encode(), "application/json")

    def send_html(self, text: str) -> None:
        self.send(200, text.encode(), "text/html; charset=utf-8")

    def not_found(self) -> None:
        self.send(404, b"Not found\n", "text/plain; charset=utf-8")

    def send_file(self, path: Path, cache: str) -> None:
        if not path.is_file():
            return self.not_found()
        content_type = mimetypes.guess_type(path.name)[0] or "application/octet-stream"
        if path.suffix == ".excalidraw":
            content_type = "application/json"
        if content_type.startswith("text/") or content_type in ("application/javascript", "application/json"):
            content_type += "; charset=utf-8"
        self.send(200, path.read_bytes(), content_type, cache=cache)

    # -- routing --------------------------------------------------------------

    def route(self) -> list[str] | None:
        """Path segments below the token prefix, or None when the prefix does not match."""
        path = urlsplit(self.path).path
        prefix = self.server.prefix
        if prefix and not (path == prefix or path.startswith(prefix + "/")):
            return None
        rest = path[len(prefix) :]
        if rest == "":
            self.send_response(308)
            self.send_header("Location", f"{prefix}/")
            self.send_header("Content-Length", "0")
            self.end_headers()
            return []
        return [unquote(part) for part in rest.split("/")[1:]]

    def do_HEAD(self) -> None:
        self.do_GET()

    def do_GET(self) -> None:
        parts = self.route()
        if parts is None:
            return self.not_found()
        if parts == []:
            return
        server = self.server
        if parts == [""]:
            return self.send_html(index_html(server.root, server.version))
        if parts == ["healthz"]:
            return self.send_json(200, {"ok": True, "version": server.version, "root": str(server.root), "pid": os.getpid()})
        if parts[0] == "static" and len(parts) >= 3:
            rel = safe_relative("/".join(parts[2:]))
            if rel is None:
                return self.not_found()
            return self.send_file(ASSETS / rel, "public, max-age=31536000, immutable")
        if parts[0] == "a" and len(parts) >= 2:
            directory = server.page_dir(parts[1])
            if directory is None:
                return self.not_found()
            if len(parts) == 2:
                self.send_response(308)
                self.send_header("Location", f"{parts[1]}/")
                self.send_header("Content-Length", "0")
                self.end_headers()
                return
            if parts[2:] == [""]:
                source = directory / "page.md"
                updated = max(stat[0] for stat in tree_signature(directory).values()) / 1e9
                text = source.read_text(encoding="utf-8", errors="replace")
                return self.send_html(page_html(parts[1], text, directory, server.version, updated))
            if parts[2:] == ["events"]:
                return self.events(directory)
            if parts[2] == "files" and len(parts) > 3:
                rel = safe_relative("/".join(parts[3:]))
                if rel is None:
                    return self.not_found()
                return self.send_file(directory / rel, "no-cache")
        self.not_found()

    def events(self, directory: Path) -> None:
        """Server-sent events: one `change` per batch of files that changed on disk."""
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Connection", "close")
        self.send_header("X-Accel-Buffering", "no")
        self.end_headers()
        self.close_connection = True
        seen = tree_signature(directory)
        idle = 0.0
        try:
            self.wfile.write(b": ready\n\n")
            self.wfile.flush()
            while not self.server.closing.wait(0.7):
                current = tree_signature(directory) if directory.is_dir() else {}
                changed = sorted({*current, *seen} - {name for name in current if current[name] == seen.get(name)})
                if changed:
                    files = {}
                    for name in changed:
                        path = directory / name
                        files[name] = hashlib.sha256(path.read_bytes()).hexdigest() if path.is_file() else None
                    self.wfile.write(f"event: change\ndata: {json.dumps({'files': files})}\n\n".encode())
                    self.wfile.flush()
                    seen, idle = current, 0.0
                else:
                    idle += 0.7
                    if idle >= 20:
                        self.wfile.write(b": keepalive\n\n")
                        self.wfile.flush()
                        idle = 0.0
        except (BrokenPipeError, ConnectionResetError, OSError):
            pass

    def read_body(self, limit: int) -> bytes | None:
        try:
            length = int(self.headers.get("Content-Length", ""))
        except ValueError:
            self.send_json(411, {"error": "Content-Length required"})
            return None
        if length > limit:
            self.close_connection = True
            self.send_json(413, {"error": f"body larger than {limit} bytes"})
            return None
        return self.rfile.read(length)

    def do_PUT(self) -> None:
        parts = self.route()
        if parts is None or len(parts) < 4 or parts[0] != "a" or parts[2] != "files":
            return self.not_found()
        directory = self.server.page_dir(parts[1])
        rel = safe_relative("/".join(parts[3:]))
        if directory is None or rel is None:
            return self.not_found()
        page = render_page((directory / "page.md").read_text(encoding="utf-8", errors="replace"))
        if rel not in page.scenes:
            return self.send_json(403, {"error": "only a scene named by an excalidraw block on this page can be written"})
        body = self.read_body(MAX_SCENE_BYTES)
        if body is None:
            return
        try:
            scene = json.loads(body)
            if not isinstance(scene, dict) or scene.get("type") != "excalidraw" or not isinstance(scene.get("elements"), list):
                raise ValueError("not an Excalidraw scene")
        except ValueError as exc:
            return self.send_json(400, {"error": str(exc)})
        data = (json.dumps(scene, indent=2, ensure_ascii=False) + "\n").encode()
        try:
            atomic_write(directory / rel, data, create_only=self.headers.get("If-None-Match") == "*")
        except FileExistsError:
            return self.send_json(412, {"error": "scene already exists, reload to see the saved version"})
        self.send_json(200, {"saved": rel, "sha256": hashlib.sha256(data).hexdigest()})

    def do_POST(self) -> None:
        parts = self.route()
        if parts is None or len(parts) != 3 or parts[0] != "a" or parts[2] != "report":
            return self.not_found()
        directory = self.server.page_dir(parts[1])
        if directory is None:
            return self.not_found()
        body = self.read_body(MAX_REPORT_BYTES)
        if body is None:
            return
        try:
            report = json.loads(body)
            errors = [
                {"figure": str(item.get("figure", ""))[:40], "kind": str(item.get("kind", ""))[:40], "message": str(item.get("message", ""))[:600]}
                for item in report.get("errors", [])[:50]
            ]
            figures = int(report.get("figures", 0))
        except (ValueError, AttributeError, TypeError):
            return self.send_json(400, {"error": "bad report"})
        source = directory / "page.md"
        record = {
            "at": now_iso(),
            "page_sha256": hashlib.sha256(source.read_bytes()).hexdigest(),
            "figures": figures,
            "errors": errors,
        }
        atomic_write(state_dir(self.server.root) / "reports" / f"{parts[1]}.json", (json.dumps(record, indent=2) + "\n").encode())
        self.send_json(200, {"ok": True})


# ── addresses and state ───────────────────────────────────────────────────────


def resolve_root(value: str | None) -> Path:
    return Path(value or os.environ.get("VIZ_ROOT") or DEFAULT_ROOT).expanduser().resolve()


def state_dir(root: Path) -> Path:
    return root / ".viz"


def write_private_state(path: Path, data: bytes) -> None:
    """Create exclusively with mode 0600 before publishing any bearer data."""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, name = tempfile.mkstemp(dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
        os.replace(name, path)
    finally:
        Path(name).unlink(missing_ok=True)


def load_token(root: Path) -> str:
    path = state_dir(root) / "token"
    if path.exists():
        token = path.read_text(encoding="utf-8").strip()
        if not TOKEN_RE.fullmatch(token):
            raise ValueError("invalid stored viz token")
        return token
    token = secrets.token_urlsafe(9)
    write_private_state(path, (token + "\n").encode())
    return token


def reachable_hosts(explicit: str | None) -> list[str]:
    """Hostnames to print, most useful first: explicit, tailnet address, LAN address, localhost."""
    hosts: list[str] = []
    if explicit or os.environ.get("VIZ_HOST"):
        hosts.append(explicit or os.environ["VIZ_HOST"])
    try:
        out = subprocess.run(["tailscale", "ip", "-4"], capture_output=True, text=True, timeout=3)
        if out.returncode == 0 and out.stdout.strip():
            hosts.append(out.stdout.split()[0])
    except (OSError, subprocess.SubprocessError):
        pass
    try:
        with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as probe:
            probe.connect(("192.0.2.1", 9))  # no packet is sent; this only selects the outbound interface
            hosts.append(probe.getsockname()[0])
    except OSError:
        pass
    hosts.append("localhost")
    return list(dict.fromkeys(hosts))


def pid_alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def valid_prefix(prefix: str) -> bool:
    return prefix.startswith("/") and bool(TOKEN_RE.fullmatch(prefix[1:]))


class UnverifiedServer(Exception):
    """Keep the server record until the process can be identified."""


def read_server(root: Path) -> dict[str, Any] | None:
    """Return None only for a missing record or a confirmed dead process."""
    path = state_dir(root) / "server.json"
    try:
        try:
            raw = path.read_text(encoding="utf-8")
        except FileNotFoundError:
            if path.is_symlink():
                raise UnverifiedServer
            return None
        info = json.loads(raw)
        if not isinstance(info, dict) or type(info.get("pid")) is not int or info["pid"] <= 0:
            raise UnverifiedServer
        if (info.get("root") != str(root)
                or type(info.get("port")) is not int or not 0 < info["port"] <= 65535
                or not isinstance(info.get("bind"), str) or not info["bind"]
                or not isinstance(info.get("hosts"), list) or not info["hosts"]
                or not all(isinstance(host, str) and host for host in info["hosts"])
                or not isinstance(info.get("prefix"), str)
                or (info["prefix"] and not valid_prefix(info["prefix"]))):
            raise UnverifiedServer
        address = ipaddress.IPv4Address(info.get("address", "127.0.0.1"))
        if not pid_alive(info["pid"]):
            return None
        # The probe carries a bearer token to the local listener.
        probe = build_opener(ProxyHandler({}))
        with probe.open(f"http://{address}:{info['port']}{info['prefix']}/healthz", timeout=2) as response:
            health = json.load(response)
        # Older records without an address predate PID reporting.
        expected_pid = info["pid"] if "address" not in info else None
        if (not isinstance(health, dict) or health.get("ok") is not True
                or health.get("root") != str(root) or health.get("pid", expected_pid) != info["pid"]
                or not isinstance(health.get("version"), str) or not health["version"]):
            raise UnverifiedServer
        info["version"] = health["version"]
        return info
    except (OSError, HTTPException, ValueError, OverflowError, TypeError, RecursionError) as exc:
        raise UnverifiedServer from exc


def terminate(pid: int, timeout: float = 5.0) -> bool:
    try:
        os.kill(pid, signal.SIGTERM)
    except ProcessLookupError:
        return True
    deadline = time.time() + timeout
    while time.time() < deadline:
        if not pid_alive(pid):
            return True
        time.sleep(0.1)
    return False


def resolve_page(arg: str, root: Path) -> tuple[str, Path] | None:
    """(slug, page.md path) from a slug under the root or a path to a page or its directory."""
    candidate = Path(arg).expanduser()
    if candidate.is_dir():
        candidate = candidate / "page.md"
    if candidate.is_file():
        return candidate.resolve().parent.name, candidate.resolve()
    if SLUG_RE.match(arg) and (root / arg / "page.md").is_file():
        return arg, root / arg / "page.md"
    return None


# ── commands ──────────────────────────────────────────────────────────────────


def cmd_new(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    if not SLUG_RE.match(args.slug):
        print("ERROR: slug must be lowercase letters, digits, and hyphens (at most 64 characters)", file=sys.stderr)
        return 2
    target = root / args.slug / "page.md"
    title = args.title or args.slug.replace("-", " ").capitalize()
    text = (ASSETS / "page-template.md").read_text(encoding="utf-8")
    text = text.replace("{{title}}", title.replace("\n", " ")).replace("{{summary}}", (args.summary or "").replace("\n", " "))
    try:
        atomic_write(target, text.encode(), create_only=True)
    except FileExistsError:
        print(f"ERROR: {target} already exists; edit it, or pick another slug", file=sys.stderr)
        return 2
    print(f"VIZ_PAGE={target}")
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    found = resolve_page(args.page, root)
    if not found:
        print(f"ERROR: no page at {args.page!r} (a slug under {root}, or a path to page.md)", file=sys.stderr)
        return 2
    _, source = found
    page = render_page(source.read_text(encoding="utf-8"), source.parent)
    for issue in page.issues:
        print(issue)
    errors = sum(issue.level == "error" for issue in page.issues)
    warnings = len(page.issues) - errors
    print(f"VIZ_CHECK={'fail' if errors or (args.strict and warnings) else 'ok'} errors={errors} warnings={warnings} "
          f"visuals={page.visuals} words={page.words}")
    return 1 if errors or (args.strict and warnings) else 0


def run_foreground(args: argparse.Namespace, root: Path) -> int:
    try:
        token = "" if args.no_token else load_token(root)
    except ValueError:
        print("ERROR: invalid stored token, use a fresh root", file=sys.stderr)
        return 1
    httpd = VizServer((args.bind, args.port), root, token)
    address, port = httpd.server_address
    wildcard = address == "0.0.0.0"
    info = {
        "pid": os.getpid(),
        "port": port,
        "bind": args.bind,
        "prefix": httpd.prefix,
        "address": "127.0.0.1" if wildcard else address,
        "hosts": reachable_hosts(args.host) if wildcard else [args.host or os.environ.get("VIZ_HOST") or address],
        "root": str(root),
        "started_at": now_iso(),
    }
    write_private_state(state_dir(root) / "server.json", (json.dumps(info, indent=2) + "\n").encode())

    def shutdown(*_: Any) -> None:
        httpd.closing.set()
        threading.Thread(target=httpd.shutdown, daemon=True).start()

    signal.signal(signal.SIGTERM, shutdown)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.closing.set()
        httpd.server_close()
    return 0


def urls_for(info: dict[str, Any], slug: str | None) -> list[str]:
    path = f"{info['prefix']}/a/{slug}/" if slug else f"{info['prefix']}/"
    return [f"http://{host}:{info['port']}{path}" for host in info["hosts"]]


def port_free(bind: str, port: int) -> bool:
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        try:
            probe.bind((bind, port))
        except OSError:
            return False
    return True


def matches_exposure(info: dict[str, Any], args: argparse.Namespace) -> bool:
    if info.get("bind") != args.bind:
        return False
    prefix = info.get("prefix")
    if args.no_token:
        return prefix == ""
    return isinstance(prefix, str) and valid_prefix(prefix)


def cmd_serve(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    root.mkdir(parents=True, exist_ok=True)
    if args.foreground:
        if read_server(root):
            print("ERROR: a server is already running for this root", file=sys.stderr)
            return 1
        return run_foreground(args, root)
    slug = None
    if args.page:
        found = resolve_page(args.page, root)
        if not found or found[1].parent.parent != root:
            print(f"ERROR: no page {args.page!r} under {root}; create it with `new`", file=sys.stderr)
            return 2
        slug = found[0]
    existing = read_server(root)
    if existing and not args.restart and not matches_exposure(existing, args):
        print("ERROR: running server has different --bind or token settings. "
              "Use a separate --root or --restart to change access for all pages.", file=sys.stderr)
        return 1
    stale = bool(existing) and existing.get("version") != asset_version()  # the skill was updated under it
    if existing and not (args.restart or stale):
        return print_serve(existing, slug, reused=True)
    if existing and not terminate(int(existing["pid"])):
        print(f"ERROR: could not stop running server pid {existing['pid']}", file=sys.stderr)
        return 1
    (state_dir(root) / "server.json").unlink(missing_ok=True)
    port = args.port
    if port and not port_free(args.bind, port):
        port = 0  # the default port belongs to something else: take any free one
    cmd = [sys.executable, str(Path(__file__).resolve()), f"--root={root}", "serve", "--foreground", f"--bind={args.bind}", f"--port={port}"]
    if args.host:
        cmd.append(f"--host={args.host}")
    if args.no_token:
        cmd.append("--no-token")
    state_dir(root).mkdir(parents=True, exist_ok=True)
    with open(state_dir(root) / "server.log", "ab") as log:
        subprocess.Popen(cmd, stdin=subprocess.DEVNULL, stdout=log, stderr=subprocess.STDOUT, start_new_session=True, close_fds=True)
    deadline = time.time() + 15
    while time.time() < deadline:
        info = read_server(root)
        if info:
            if not matches_exposure(info, args):
                print("ERROR: unexpected server exposure settings after startup", file=sys.stderr)
                return 1
            return print_serve(info, slug, reused=False)
        time.sleep(0.2)
    print(f"ERROR: server did not start; see {state_dir(root) / 'server.log'}", file=sys.stderr)
    return 1


def print_serve(info: dict[str, Any], slug: str | None, reused: bool) -> int:
    urls = urls_for(info, slug)
    print(json.dumps({"urls": urls, "port": info["port"], "pid": info["pid"], "root": info["root"], "reused": reused}))
    print(f"VIZ_URL={urls[0]}")
    return 0


def cmd_status(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    info = read_server(root)
    out: dict[str, Any] = {"root": str(root), "running": bool(info)}
    if info:
        out.update(port=info["port"], pid=info["pid"], url=urls_for(info, None)[0])
    if args.page:
        found = resolve_page(args.page, root)
        if not found:
            print(f"ERROR: no page {args.page!r} under {root}", file=sys.stderr)
            return 2
        slug, source = found
        report_path = state_dir(root) / "reports" / f"{slug}.json"
        report = json.loads(report_path.read_text(encoding="utf-8")) if report_path.exists() else None
        current = hashlib.sha256(source.read_bytes()).hexdigest()
        if report is None:
            out["browser"] = "no browser report received"
        elif report["page_sha256"] != current:
            out["browser"] = "no report received since page.md last changed"
        else:
            out["browser"] = {"untrusted": True, "reported_at": report["at"], "figures": report["figures"], "errors": report["errors"]}
        if info:
            out["url"] = urls_for(info, slug)[0]
    else:
        out["pages"] = [item["slug"] for item in list_pages(root)] if root.is_dir() else []
    print(json.dumps(out, indent=2))
    browser = out.get("browser")
    return 1 if isinstance(browser, dict) and browser["errors"] else 0


def cmd_stop(args: argparse.Namespace) -> int:
    root = resolve_root(args.root)
    info = read_server(root)
    if not info:
        print("no server running for this root")
        return 0
    if not terminate(int(info["pid"])):
        print(f"ERROR: could not stop server pid {info['pid']}", file=sys.stderr)
        return 1
    (state_dir(root) / "server.json").unlink(missing_ok=True)
    print(f"stopped pid {info['pid']}")
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--root", help="directory holding the pages (default: $VIZ_ROOT, else ~/.tmp/viz)")
    sub = parser.add_subparsers(dest="command", required=True)

    p = sub.add_parser("new", help="scaffold a page from the template")
    p.add_argument("slug")
    p.add_argument("--title")
    p.add_argument("--summary")
    p.set_defaults(func=cmd_new)

    p = sub.add_parser("check", help="validate a page without a browser")
    p.add_argument("page", help="slug under the root, or a path to page.md or its directory")
    p.add_argument("--strict", action="store_true", help="exit 1 on warnings too")
    p.set_defaults(func=cmd_check)

    p = sub.add_parser("serve", help="start or reuse the background server and print the URL")
    p.add_argument("page", nargs="?", help="slug to print the URL of (default: the index)")
    p.add_argument("--bind", default="0.0.0.0", help="interface to bind (default: all)")
    p.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"port (default {DEFAULT_PORT}; any free port when taken; 0 = any)")
    p.add_argument("--host", help="hostname to advertise at startup (default: $VIZ_HOST, else bound or detected address)")
    p.add_argument("--no-token", action="store_true", help="serve without the path token: anyone who can reach the port can read and edit")
    p.add_argument("--restart", action="store_true", help="restart a running server")
    p.add_argument("--foreground", action="store_true", help="run the server in this process")
    p.set_defaults(func=cmd_serve)

    p = sub.add_parser("status", help="server state; with a slug, what the browser reported for that page")
    p.add_argument("page", nargs="?")
    p.set_defaults(func=cmd_status)

    p = sub.add_parser("stop", help="stop the background server")
    p.set_defaults(func=cmd_stop)

    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except UnverifiedServer:
        print("ERROR: cannot verify the recorded viz server. Check the existing listener "
              "and server.json before retrying, or use a separate --root.", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
