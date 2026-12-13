# /// script
# requires-python = ">=3.11"
# ///
"""Export labeled Excalidraw shapes and explicitly bound edges as a Mermaid flowchart."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

from diagram_io import read_scene, write_output


NODE_TYPES = {"rectangle", "diamond", "ellipse"}
EDGE_TYPES = {"arrow", "line"}
RESERVED_IDS = {
    "call", "class", "classDef", "click", "end", "flowchart", "graph",
    "href", "interpolate", "linkStyle", "style", "subgraph",
}
# Mermaid decodes decimal entities after parsing. Backslashes cannot quote a
# double quote in a flowchart label, and directives run even inside strings.
LABEL_ESCAPES = str.maketrans({char: f"#{ord(char)};" for char in '"#$%&<>\\`|'})


def unique_identifier(raw: str, used: set[str]) -> str:
    base = re.sub(r"[^0-9A-Za-z_]+", "_", raw).strip("_") or "node"
    if base[0].isdigit() or base in RESERVED_IDS:
        base = f"node_{base}"
    name = base
    suffix = 2
    while name in used:
        name = f"{base}_{suffix}"
        suffix += 1
    used.add(name)
    return name


def mermaid_label(value: str) -> str:
    escaped = value.translate(LABEL_ESCAPES).replace(":fa-", "#58;fa-")
    # Mermaid's flowchart lexer treats an entire line containing "direction LR"
    # (and its variants) as layout syntax, even inside a quoted condition.
    text = "<br/>".join(escaped.splitlines())
    return re.sub(r"direction(?=\s+(?:TB|BT|RL|LR|TD))", "#100;irection", text)


def position(item: dict) -> tuple[float, float]:
    x, y = item.get("x", 0), item.get("y", 0)
    if not all(isinstance(value, (float, int)) for value in (x, y)):
        raise ValueError(f"Expected numeric coordinates on {item['id']!r}")
    return y, x


def collect_text(elements: list[dict]) -> tuple[dict[str, str], list[tuple[dict, str]]]:
    containers = {e["id"] for e in elements if e["type"] in NODE_TYPES | EDGE_TYPES}
    labels = {}
    standalone = []
    for item in elements:
        if item["type"] != "text":
            continue
        original = item.get("originalText")
        value = item.get("text", original)
        if value is None:
            continue
        if not isinstance(value, str):
            raise ValueError(f"Expected a string label on {item['id']!r}")
        # Bound text can gain soft line breaks. Keep edits if the words differ.
        if isinstance(original, str) and original.split() == value.split():
            value = original
        text = value.strip()
        if not text:
            continue
        key = item.get("containerId")
        if key is None:
            standalone.append((item, text))
        elif not isinstance(key, str) or key not in containers:
            print(f"WARNING: Skipping text {item['id']!r} with missing or unsupported container", file=sys.stderr)
        elif key in labels:
            raise ValueError(f"Multiple text labels bound to {key!r}")
        else:
            labels[key] = text
    return labels, sorted(standalone, key=lambda pair: position(pair[0]))


def node_syntax(kind: str, text: str) -> str:
    label = mermaid_label(text)
    if kind == "diamond":
        return f'{{"{label}"}}'
    if kind == "ellipse":
        return f'(("{label}"))'
    return f'["{label}"]'


def edge_syntax(edge: dict, nodes: dict[str, str], label: str | None) -> str | None:
    endpoints = []
    for key in ("startBinding", "endBinding"):
        binding = edge.get(key)
        target = binding.get("elementId") if isinstance(binding, dict) else None
        if not isinstance(target, str) or target not in nodes:
            print(f"WARNING: Skipping {edge['id']!r}. {key} must reference a labeled shape", file=sys.stderr)
            return None
        endpoints.append(nodes[target])
    source, target = endpoints

    # An omitted end marker on an arrow means the usual forward arrow.
    # Explicit null instead means a connector without an end marker.
    start = edge.get("startArrowhead")
    end = edge.get("endArrowhead", "arrow" if edge["type"] == "arrow" else None)
    if any(head not in (None, "arrow", "triangle") for head in (start, end)):
        print(f"WARNING: Skipping {edge['id']!r} with unsupported arrowhead", file=sys.stderr)
        return None
    if start and not end:
        source, target = target, source
    dotted = edge.get("strokeStyle") in ("dashed", "dotted")
    if start and end:
        operator = "<-.->" if dotted else "<-->"
    elif start or end:
        operator = "-.->" if dotted else "-->"
    else:
        operator = "-.-" if dotted else "---"
    condition = f'|"{mermaid_label(label)}"|' if label else ""
    return f"    {source} {operator}{condition} {target}"


def convert_to_mermaid(data: dict) -> str:
    direction = data.get("appState", {}).get("excalidrawDiagramDirection", "TD")
    if direction not in ("TD", "TB", "LR", "RL", "BT"):
        raise ValueError("Expected excalidrawDiagramDirection to be TD, TB, LR, RL or BT")

    elements = [item for item in data["elements"] if not item.get("isDeleted")]
    labels, standalone = collect_text(elements)
    nodes = {}
    used = set()
    shapes = []
    edges = []
    for item in elements:
        kind = item["type"]
        if kind in NODE_TYPES and item["id"] in labels:
            shapes.append(item)
        elif kind in EDGE_TYPES:
            edges.append(item)
        elif kind != "text":
            print(f"WARNING: Skipping unlabeled or unsupported {kind!r} {item['id']!r}", file=sys.stderr)
    if not shapes:
        raise ValueError("Scene does not contain any labeled flowchart nodes")

    shapes.sort(key=position)
    node_floor = position(shapes[0])[0]
    lines = [f"flowchart {direction}"]
    for shape in shapes:
        key = shape["id"]
        nodes[key] = unique_identifier(key, used)
        lines.append(f"    {nodes[key]}{node_syntax(shape['type'], labels[key])}")
    for edge in edges:
        line = edge_syntax(edge, nodes, labels.get(edge["id"]))
        if line:
            lines.append(line)

    headings = []
    for index, (item, text) in enumerate(standalone):
        if position(item)[0] < node_floor:
            comment = " ".join(text.split()).replace("%", "#37;").replace("{", "#123;")
            headings.append(f"%% {comment}")
        else:
            name = unique_identifier(f"note_{index}_{item['id']}", used)
            lines.append(f'    {name}["{mermaid_label(text)}"]')
    return "\n".join(headings + lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Source .excalidraw file")
    parser.add_argument("-o", "--output", type=Path, help="Destination .mmd file (default: beside the input)")
    parser.add_argument("--force", action="store_true", help="Replace a different existing output")
    args = parser.parse_args()
    try:
        output = args.output or args.input.with_suffix(".mmd")
        text = convert_to_mermaid(read_scene(args.input))
        write_output(output, text.encode("utf-8"), source=args.input, force=args.force)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"ERROR: {exc}\n")
    print(output)


if __name__ == "__main__":
    main()
