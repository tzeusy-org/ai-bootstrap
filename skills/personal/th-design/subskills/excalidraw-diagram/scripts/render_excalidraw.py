# /// script
# requires-python = ">=3.11"
# dependencies = [
#   "playwright==1.65.3",
# ]
# ///
"""Export a native scene to a PNG, an SVG or a self-contained editable HTML document.

Usage:
    uv run scripts/render_excalidraw.py --install-browser
    uv run scripts/render_excalidraw.py path/to/diagram.excalidraw
    uv run scripts/render_excalidraw.py path/to/diagram.excalidraw --format svg
    uv run scripts/render_excalidraw.py path/to/diagram.excalidraw --theme midnight
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

from diagram_browser import editor_page
from diagram_io import binding_errors, read_scene, write_output
from diagram_html import editable_html


MAX_BOUND_TEXT_WIDTH_RATIO = 0.75
MAX_BOUND_TEXT_HEIGHT_RATIO = 0.65
MIN_BOUND_TEXT_HORIZONTAL_PADDING = 24
MIN_BOUND_TEXT_VERTICAL_PADDING = 14


@dataclass(frozen=True)
class Theme:
    name: str
    mode: str
    background: str
    fills: dict[str, str]
    strokes: dict[str, str]
    text: dict[str, str]
    evidence: dict[str, str]
    preserve: tuple[str, ...]

    @classmethod
    def from_dict(cls, data: dict) -> "Theme":
        return cls(
            name=data["name"],
            mode=data["mode"],
            background=data["background"],
            fills=data.get("fills", {}),
            strokes=data.get("strokes", {}),
            text=data.get("text", {}),
            evidence=data.get("evidence", {}),
            preserve=tuple(data.get("preserve", [])),
        )


@dataclass(frozen=True)
class ThemeCatalog:
    default_theme: str
    themes: dict[str, Theme]

    def get_theme(self, name: str | None = None) -> Theme:
        theme_name = name or self.default_theme
        try:
            return self.themes[theme_name]
        except KeyError as exc:
            known = ", ".join(sorted(self.themes))
            raise ValueError(f"Unknown theme '{theme_name}'. Known themes: {known}") from exc


def skill_root() -> Path:
    return Path(__file__).resolve().parents[1]


def load_theme_catalog(skill_dir: Path | None = None) -> ThemeCatalog:
    root = skill_dir or skill_root()
    theme_dir = root / "references" / "themes"
    catalog_path = theme_dir / "catalog.json"
    raw_catalog = json.loads(catalog_path.read_text(encoding="utf-8"))

    themes: dict[str, Theme] = {}
    for theme_name, filename in raw_catalog["themes"].items():
        theme_path = theme_dir / filename
        theme_data = json.loads(theme_path.read_text(encoding="utf-8"))
        themes[theme_name] = Theme.from_dict(theme_data)

    return ThemeCatalog(default_theme=raw_catalog["default_theme"], themes=themes)


def document_theme_name(data: dict, catalog: ThemeCatalog) -> str:
    app_state = data.get("appState", {})
    return app_state.get("excalidrawDiagramTheme", catalog.default_theme)


def theme_color_groups(theme: Theme, property_name: str, element_type: str) -> tuple[dict[str, str], ...]:
    if property_name == "backgroundColor":
        return (theme.fills, theme.evidence)

    if property_name == "strokeColor" and element_type == "text":
        return (theme.text, theme.evidence, theme.strokes)

    return (theme.strokes,)


def find_color_slot(theme: Theme, property_name: str, element_type: str, color: str) -> tuple[str, str] | None:
    for group_name, group in (
        ("fills", theme.fills),
        ("evidence", theme.evidence),
        ("text", theme.text),
        ("strokes", theme.strokes),
    ):
        if group not in theme_color_groups(theme, property_name, element_type):
            continue
        for slot_name, slot_color in group.items():
            if slot_color.lower() == color.lower():
                return (group_name, slot_name)

    return None


def resolve_target_color(theme: Theme, group_name: str, slot_name: str) -> str | None:
    group = getattr(theme, group_name, None)
    if not isinstance(group, dict):
        return None
    return group.get(slot_name)


def apply_theme(data: dict, catalog: ThemeCatalog, target_theme_name: str, source_theme_name: str | None = None) -> dict:
    source_theme = catalog.get_theme(source_theme_name or document_theme_name(data, catalog))
    target_theme = catalog.get_theme(target_theme_name)

    app_state = data.setdefault("appState", {})
    app_state["viewBackgroundColor"] = target_theme.background
    app_state["exportWithDarkMode"] = False
    app_state["excalidrawDiagramTheme"] = target_theme.name
    app_state["excalidrawDiagramMode"] = target_theme.mode

    preserve = {"transparent", *source_theme.preserve, *target_theme.preserve}
    containers = {item.get("id"): item.get("type") for item in data.get("elements", [])}

    for element in data.get("elements", []):
        element_type = element.get("type", "")
        # Generated connectors and bound labels have semantic roles. A
        # palette can reuse the same hex for several unrelated slots.
        role = None
        if element_type == "arrow":
            role = source_theme.text["subtitle"], target_theme.text["subtitle"]
        elif element_type == "line":
            role = source_theme.strokes["structural"], target_theme.strokes["structural"]
        elif element_type == "text" and element.get("containerId"):
            parent = containers.get(element["containerId"])
            if parent in {"arrow", "line"}:
                role = source_theme.text["body"], target_theme.text["body"]
            elif parent in {"rectangle", "ellipse", "diamond"}:
                role = source_theme.text["on_" + source_theme.mode], target_theme.text["on_" + target_theme.mode]
        for property_name in ("strokeColor", "backgroundColor"):
            color = element.get(property_name)
            if not isinstance(color, str) or color.lower() in preserve:
                continue
            if property_name == "strokeColor" and role and color.lower() == role[0].lower():
                element[property_name] = role[1]
                continue
            if property_name == "backgroundColor" and color.lower() == source_theme.background.lower():
                element[property_name] = target_theme.background
                continue

            slot = find_color_slot(source_theme, property_name, element_type, color)
            if slot is None:
                continue

            group_name, slot_name = slot
            target_color = resolve_target_color(target_theme, group_name, slot_name)
            if target_color:
                element[property_name] = target_color

    return data


def summarize_text_label(text: str, limit: int = 64) -> str:
    normalized = text.replace("\n", " / ").strip()
    if len(normalized) <= limit:
        return normalized
    return normalized[: limit - 3] + "..."


def lint_layout_warnings(data: dict) -> list[str]:
    warnings: list[str] = []
    elements = data.get("elements", [])
    elements_by_id = {
        element["id"]: element
        for element in elements
        if isinstance(element, dict) and isinstance(element.get("id"), str) and not element.get("isDeleted")
    }

    for element in elements:
        if element.get("isDeleted") or element.get("type") != "text":
            continue

        container_id = element.get("containerId")
        if not isinstance(container_id, str):
            continue

        container = elements_by_id.get(container_id)
        if container is None or container.get("type") not in {"rectangle", "diamond", "ellipse"}:
            continue

        container_width = abs(float(container.get("width", 0) or 0))
        container_height = abs(float(container.get("height", 0) or 0))
        text_width = abs(float(element.get("width", 0) or 0))
        text_height = abs(float(element.get("height", 0) or 0))
        if container_width <= 0 or container_height <= 0 or text_width <= 0 or text_height <= 0:
            continue

        container_x = float(container.get("x", 0) or 0)
        container_y = float(container.get("y", 0) or 0)
        text_x = float(element.get("x", 0) or 0)
        text_y = float(element.get("y", 0) or 0)

        left_padding = text_x - container_x
        right_padding = (container_x + container_width) - (text_x + text_width)
        top_padding = text_y - container_y
        bottom_padding = (container_y + container_height) - (text_y + text_height)

        label = summarize_text_label(element.get("text") or element.get("originalText") or element["id"])
        width_ratio = text_width / container_width
        height_ratio = text_height / container_height

        if width_ratio > MAX_BOUND_TEXT_WIDTH_RATIO:
            warnings.append(
                f"Bound text '{label}' uses {width_ratio:.0%} of container '{container_id}' width; target <= 75%."
            )

        if height_ratio > MAX_BOUND_TEXT_HEIGHT_RATIO:
            warnings.append(
                f"Bound text '{label}' uses {height_ratio:.0%} of container '{container_id}' height; target <= 65%."
            )

        if min(left_padding, right_padding) < MIN_BOUND_TEXT_HORIZONTAL_PADDING:
            warnings.append(
                f"Bound text '{label}' in container '{container_id}' has horizontal padding below 24px."
            )

        if min(top_padding, bottom_padding) < MIN_BOUND_TEXT_VERTICAL_PADDING:
            warnings.append(
                f"Bound text '{label}' in container '{container_id}' has vertical padding below 14px."
            )

    return warnings


def compute_bounding_box(elements: list[dict]) -> tuple[float, float, float, float]:
    min_x = float("inf")
    min_y = float("inf")
    max_x = float("-inf")
    max_y = float("-inf")

    for element in elements:
        if element.get("isDeleted"):
            continue

        x = element.get("x", 0)
        y = element.get("y", 0)
        width = element.get("width", 0)
        height = element.get("height", 0)

        if element.get("type") in ("arrow", "line") and "points" in element:
            for point_x, point_y in element["points"]:
                min_x = min(min_x, x + point_x)
                min_y = min(min_y, y + point_y)
                max_x = max(max_x, x + point_x)
                max_y = max(max_y, y + point_y)
        else:
            min_x = min(min_x, x)
            min_y = min(min_y, y)
            max_x = max(max_x, x + abs(width))
            max_y = max(max_y, y + abs(height))

    if min_x == float("inf"):
        return (0, 0, 800, 600)

    return (min_x, min_y, max_x, max_y)


def default_output_path(excalidraw_path: Path, fmt: str, theme_name: str, default_theme_name: str = "default") -> Path:
    if theme_name == default_theme_name:
        return excalidraw_path.with_suffix(f".{fmt}")

    return excalidraw_path.with_suffix("").with_name(f"{excalidraw_path.stem}_{theme_name}.{fmt}")


def install_browser() -> None:
    subprocess.run([sys.executable, "-m", "playwright", "install", "chromium"], check=True)


def export_image(page, data: dict, fmt: str) -> bytes:
    """Pass scene data as a value. No scene content becomes executable code."""
    page.evaluate("""async scene => {
        const svg = await window.VizExcalidraw.exportToSvg({
            elements: scene.elements.filter(element => !element.isDeleted),
            appState: {exportWithDarkMode: false, ...scene.appState, exportBackground: true, exportScale: 1},
            files: scene.files || {},
        });
        document.body.replaceChildren(svg);
        await document.fonts.ready;
    }""", data)
    svg = page.locator("body > svg")
    if fmt == "svg":
        return svg.evaluate("el => el.outerHTML").encode("utf-8")
    return svg.screenshot(type="png")


def render(
    excalidraw_path: Path,
    output_path: Path | None = None,
    scale: int = 2,
    max_width: int = 1920,
    fmt: str = "png",
    theme_name: str | None = None,
    *,
    force: bool = False,
    title: str | None = None,
) -> Path:
    data = read_scene(excalidraw_path)
    for warning in lint_layout_warnings(data):
        print(f"WARNING: Layout risks detected: {warning}", file=sys.stderr)

    catalog = load_theme_catalog()
    name = theme_name or document_theme_name(data, catalog)
    catalog.get_theme(name)
    if theme_name:
        apply_theme(data, catalog, name)
    if output_path is None:
        output_path = default_output_path(excalidraw_path, fmt, name, catalog.default_theme)

    if fmt == "html":
        content = editable_html(data, title or excalidraw_path.stem)
    else:
        if fmt not in {"png", "svg"} or min(scale, max_width) <= 0:
            raise ValueError("Expected PNG or SVG and a positive scale and width")
        x1, y1, x2, y2 = compute_bounding_box(data["elements"])
        size = (min(int(x2 - x1 + 160), max_width), max(int(y2 - y1 + 160), 600))
        with editor_page(size=size, scale=scale) as page:
            content = export_image(page, data, fmt)

    write_output(output_path, content, source=excalidraw_path, force=force)
    return output_path


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Export an Excalidraw scene to PNG, SVG or editable HTML")
    parser.add_argument("input", nargs="?", type=Path, help="Path to .excalidraw JSON file")
    parser.add_argument("--output", "-o", type=Path, default=None, help="Output path (default: derived from input and theme)")
    parser.add_argument("--format", "-f", choices=["png", "svg", "html"], default="png", help="Output format (default: png)")
    parser.add_argument("--scale", "-s", type=int, default=2, help="Device scale factor for PNG output")
    parser.add_argument("--width", "-w", type=int, default=1920, help="Max viewport width")
    parser.add_argument("--theme", "-t", default=None, help="Theme name from references/themes/catalog.json")
    parser.add_argument("--install-browser", action="store_true", help="Install Playwright Chromium for this script environment")
    parser.add_argument("--title", help="Accessible title for the HTML document")
    parser.add_argument("--check", action="store_true", help="Check live bindings, files and label fit without rendering")
    parser.add_argument("--force", action="store_true", help="Replace a different existing output")
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.install_browser:
        install_browser()
        if args.input is None:
            return

    if args.input is None:
        parser.error("input is required unless --install-browser is used by itself")

    try:
        if args.check:
            data = read_scene(args.input)
            catalog = load_theme_catalog()
            catalog.get_theme(args.theme or document_theme_name(data, catalog))
            problems = binding_errors(data) + lint_layout_warnings(data)
            if problems:
                raise ValueError("\n".join(problems))
            print(f"OK: {args.input}")
            return
        output_path = render(
            args.input, args.output, args.scale, args.width, args.format, args.theme,
            force=args.force, title=args.title,
        )
    except (OSError, ValueError, TypeError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(output_path)


if __name__ == "__main__":
    main()
