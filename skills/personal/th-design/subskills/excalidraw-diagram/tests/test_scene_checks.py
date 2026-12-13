# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest"]
# ///
"""Verify the check command using the same scene format the authoring guide teaches."""

import json
import subprocess
import sys
from pathlib import Path


SKILL = Path(__file__).resolve().parents[1]
RENDER = SKILL / "scripts" / "render_excalidraw.py"


def run_check(source):
    return subprocess.run(
        [sys.executable, RENDER, source, "--check"], cwd=source.parent, text=True, capture_output=True
    )


def test_check_is_read_only_and_distinguishes_nodes_from_edge_labels(tmp_path):
    source = tmp_path / "flow.excalidraw"
    box = {"type": "rectangle", "id": "n", "x": 0, "y": 0, "width": 100, "height": 80,
           "boundElements": [{"type": "arrow", "id": "e"}]}
    edge = {"type": "arrow", "id": "e", "x": 100, "y": 45, "width": 30, "height": 1,
            "startBinding": {"elementId": "n"}, "boundElements": [{"type": "text", "id": "label"}]}
    label = {"type": "text", "id": "label", "containerId": "e", "x": 105, "y": 30,
             "width": 22, "height": 22, "text": "Yes"}
    scene = {"type": "excalidraw", "elements": [box, edge, label]}
    source.write_text(json.dumps(scene))
    result = run_check(source)
    assert result.returncode == 0, result.stderr
    assert list(tmp_path.iterdir()) == [source]
    assert json.loads(source.read_bytes()) == scene

    edge["boundElements"][0]["type"] = "arrow"
    source.write_text(json.dumps(scene))
    result = run_check(source)
    assert result.returncode != 0 and "label" in result.stderr and "type" in result.stderr
    edge["boundElements"][0]["type"] = "text"

    label["containerId"] = "n"
    source.write_text(json.dumps(scene))
    result = run_check(source)
    assert result.returncode != 0 and "padding" in result.stderr and "label" in result.stderr


def test_invalid_bindings_nonfinite_and_deleted_elements_fail_cleanly(tmp_path):
    source = tmp_path / "broken.excalidraw"
    rectangle = {"type": "rectangle", "id": "n", "x": 5, "y": 4, "width": 100, "height": 50}
    for elements, reason in [
        ([rectangle, rectangle], "unique"),
        ([dict(rectangle, isDeleted=True)], "deleted"),
        ([dict(rectangle, x=float("nan"))], "JSON"),
        ([dict(rectangle, boundElements=[{"id": "missing", "type": "text"}])], "missing"),
        ([{"id": "e", "type": "arrow", "endBinding": {"elementId": "missing"}}], "missing"),
        ([{"id": "a", "type": "image", "fileId": "missing"}], "missing"),
        ([dict(rectangle, width="long")], "width"),
    ]:
        source.write_text(json.dumps({"type": "excalidraw", "elements": elements}))
        result = run_check(source)
        assert result.returncode != 0 and reason in result.stderr, result.stderr
        assert "Traceback" not in result.stderr
    assert list(tmp_path.iterdir()) == [source]
