# /// script
# requires-python = ">=3.11"
# ///
"""Shared scene and file boundaries for the diagram commands."""

from __future__ import annotations

import json
import os
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
VIZ = ROOT.parent / "viz" / "assets"
EDITOR = VIZ / "vendor" / "excalidraw"


def validate_excalidraw(data: object) -> list[str]:
    if not isinstance(data, dict) or data.get("type") != "excalidraw":
        return ["Expected an Excalidraw document"]
    elements = data.get("elements")
    if not isinstance(elements, list) or not elements:
        return ["Expected a nonempty elements array"]
    for name in ("appState", "files"):
        if name in data and not isinstance(data[name], dict):
            return [f"Expected {name} to be an object"]

    ids = set()
    for item in elements:
        if not isinstance(item, dict) or not isinstance(item.get("type"), str):
            return ["Each element needs a type"]
        key = item.get("id")
        if not isinstance(key, str) or not key or key in ids:
            return ["Each element needs a unique, nonempty string id"]
        for prop in ("x", "y", "width", "height", "angle"):
            if prop in item and type(item[prop]) not in (int, float):
                return [f"Expected a number for {key}.{prop}"]
        if item.get("type") == "text" and not isinstance(item.get("text", item.get("originalText")), str):
            return [f"Expected a string for {key}.text"]
        if item.get("boundElements") is not None and (
            not isinstance(item["boundElements"], list)
            or not all(isinstance(ref, dict) for ref in item["boundElements"])
        ):
            return [f"Expected an array of bindings for {key}"]
        ids.add(key)
    if not any(not item.get("isDeleted") for item in elements):
        return ["The scene contains only deleted elements"]
    return []


def binding_errors(data: dict) -> list[str]:
    """A line drawn on top of a node is not the same as an editable binding."""
    live = {e["id"]: e for e in data["elements"] if not e.get("isDeleted")}
    errors = []
    forward, reverse = set(), set()
    for key, item in live.items():
        if item["type"] == "image" and item.get("fileId") not in data.get("files", {}):
            errors.append(f"{key} has a missing image file")
        if isinstance(item.get("containerId"), str):
            forward.add((key, item["containerId"]))
        elif item.get("containerId") is not None:
            errors.append(f"{key} has an invalid text container")
        for field in ("startBinding", "endBinding"):
            binding = item.get(field)
            if binding is not None:
                if not isinstance(binding, dict) or not isinstance(binding.get("elementId"), str):
                    errors.append(f"{key} has an invalid {field}")
                else:
                    forward.add((key, binding["elementId"]))
        for link in item.get("boundElements") or []:
            other = link.get("id")
            if isinstance(other, str):
                reverse.add((other, key))
                if other in live and link.get("type") != live[other]["type"]:
                    errors.append(f"{key} has the wrong binding type for {other}")
            else:
                errors.append(f"{key} has an invalid bound element")
    paired = forward & reverse
    for child, parent in sorted(forward | reverse):
        if child not in live or parent not in live or (child, parent) not in paired:
            errors.append(f"{child} → {parent} has a missing target or reciprocal binding")
    return errors


def read_scene(path: Path) -> dict:
    data = json.loads(path.read_text(encoding="utf-8"))
    errors = validate_excalidraw(data)
    if errors:
        raise ValueError("; ".join(errors))
    # Python's parser also accepts NaN and infinities. Browser JSON does not.
    json.dumps(data, allow_nan=False)
    return data


def check_output(path: Path, content: bytes, *, source: Path | None, force: bool) -> bool:
    """True for a write, False for an identical artifact. Never overwrite the input."""
    if path.is_symlink():
        raise ValueError(f"Refusing to write through a symlink: {path}")
    if source is not None and (path.resolve() == source.resolve() or (path.exists() and path.samefile(source))):
        raise ValueError(f"Output would replace the source: {path}")
    if not path.exists():
        return True
    if not path.is_file():
        raise ValueError(f"Expected a regular output file: {path}")
    if path.read_bytes() == content:
        return False
    if not force:
        raise ValueError(f"{path} differs. Choose a new path or use --force to replace it.")
    return True


def write_output(path: Path, content: bytes, *, source: Path | None, force: bool = False) -> None:
    if not check_output(path, content, source=source, force=force):
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(dir=path.parent, delete=False) as f:
        temporary = Path(f.name)
        try:
            f.write(content)
            f.close()
            if force:
                os.replace(temporary, path)
            else:
                # Publish only if no other writer has created a scene in the meantime.
                os.link(temporary, path)
        finally:
            temporary.unlink(missing_ok=True)
