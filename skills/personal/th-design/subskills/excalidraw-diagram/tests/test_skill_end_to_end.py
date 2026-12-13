# /// script
# requires-python = ">=3.11"
# dependencies = ["playwright==1.65.3", "pytest"]
# ///
"""Run the real converters. All generated artifacts stay under pytest's temporary root."""

import json
import subprocess
import sys
from copy import deepcopy
from dataclasses import asdict
from pathlib import Path
from xml.etree import ElementTree

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from diagram_browser import editor_page
from diagram_io import binding_errors
from excalidraw_to_mermaid import convert_to_mermaid
from mermaid_to_excalidraw import mermaid_source
from render_excalidraw import apply_theme, lint_layout_warnings, load_theme_catalog

SKILL = Path(__file__).resolve().parents[1]
SCRIPTS = SKILL / "scripts"
EXAMPLE = SKILL / "tests" / "fixtures" / "skill-workflow.mmd"
FORWARD = SCRIPTS / "mermaid_to_excalidraw.py"
RENDER = SCRIPTS / "render_excalidraw.py"


def run(directory, *args, ok=True, stdin=None):
    result = subprocess.run(
        [sys.executable, *args], cwd=directory, input=stdin, text=True, capture_output=True, timeout=45
    )
    assert result.returncode == (0 if ok else 1), result.stderr
    assert "Traceback" not in result.stderr
    return result


def test_repeatable_cli_and_equivalent_exports(tmp_path):
    # Different paths, working directories, browser processes and wall clocks.
    for name in ("first", "second"):
        root = tmp_path / name
        root.mkdir()
        result = run(root, FORWARD, EXAMPLE, "-o", "flow.excalidraw", "--html", "--svg")
        assert result.stdout.splitlines() == ["flow.excalidraw", "flow.svg", "flow.html"]
        assert not result.stderr
    root = tmp_path / "first"
    for name in ("flow.excalidraw", "flow.svg", "flow.html"):
        assert (root / name).read_bytes() == (tmp_path / "second" / name).read_bytes()

    scene = json.loads((root / "flow.excalidraw").read_bytes())
    assert len({e["id"] for e in scene["elements"]}) == len(scene["elements"])
    assert not binding_errors(scene) and not lint_layout_warnings(scene)
    assert not scene["files"] and not any(e["type"] == "image" for e in scene["elements"])
    # The checked-in example uses full Chromium. Its bundled Cascadia glyphs
    # must have the same advance in the headless shell used by the CLI and CI.
    example = json.loads((SKILL / "tests/output/skill-workflow.excalidraw").read_bytes())

    def build_width(doc):
        return next(e["width"] for e in doc["elements"] if e.get("containerId") == "build")

    assert build_width(scene) == pytest.approx(build_width(example))
    reverse = convert_to_mermaid(scene)
    assert 'check -->|"No"| revise' in reverse and 'check -->|"Yes"| publish' in reverse
    assert "revise -.-> build" in reverse
    run(root, RENDER, "flow.excalidraw", "--check")
    # Refusing non-identical replacements also checks the two export paths agree.
    for fmt in ("svg", "html"):
        run(root, RENDER, "flow.excalidraw", "-f", fmt)
    run(root, RENDER, "flow.excalidraw", "-f", "svg", "--theme", "midnight")
    for name, expected in [("flow.svg", "#1F1F1F"), ("flow_midnight.svg", "#111827")]:
        svg = ElementTree.parse(root / name).getroot()
        assert svg.find("{*}rect").get("fill") == expected
        assert "Build native scene" in "".join(svg.itertext())


def test_stdin_markdown_and_conflict_preflight(tmp_path):
    text = "~~~mermaid\nflowchart LR; A --> B\n~~~\n~~~mermaid\ngraph RL; A --> C\n~~~"
    out = tmp_path / "out.excalidraw"
    args = [FORWARD, "-", "-o", out, "--html"]
    assert "--block" in run(tmp_path, *args, stdin=text, ok=False).stderr
    args.extend(["--block", "2"])
    html = out.with_suffix(".html")
    html.write_text("reader edits")
    assert "--force" in run(tmp_path, *args, stdin=text, ok=False).stderr
    assert html.read_text() == "reader edits" and not out.exists()
    run(tmp_path, *args, "--force", stdin=text)
    scene = json.loads(out.read_bytes())
    assert scene["appState"]["excalidrawDiagramDirection"] == "RL"
    assert "A --> C" in convert_to_mermaid(scene)


def test_nested_documentation_fences_and_invalid_selection():
    tick = chr(96)
    sample = tick * 3 + "mermaid\nA\n" + tick * 3
    nested = tick * 4 + "markdown\n" + sample + "\n" + tick * 4
    source = nested + "\n" + sample.replace("A", "B")
    assert mermaid_source(source, 1) == "B"
    for value, number in [(source, 2), (source, 0), ("", None), (sample[:-3], None)]:
        with pytest.raises(ValueError):
            mermaid_source(value, number)


@pytest.mark.parametrize("source", ["pie\n\"Plan\": 3\n\"Build\": 4", "flowchart TD\n A --> (("])
def test_no_partial_or_image_fallback(tmp_path, source):
    result = run(tmp_path, FORWARD, "-", "-o", "broken.excalidraw", "--html", "--svg", stdin=source, ok=False)
    if source.startswith("pie"):
        assert "image" in result.stderr
    assert list(tmp_path.iterdir()) == []


def test_native_bindings_groups_and_loop_clearance():
    with editor_page(convert=True) as page:
        def scene(source):
            result = page.evaluate("source => DiagramTools.fromMermaid(source)", source)
            assert not binding_errors(result)
            return result

        graph = scene("flowchart TD\n A --> B{Ready?}\n B -->|Wait| B\n B -->|Yes| A_B\n A -->|Retry| B")
        by_id = {e["id"]: e for e in graph["elements"]}
        assert by_id["A_B"]["type"] == "rectangle" and by_id["B"]["type"] == "diamond"
        assert len([e for e in by_id.values() if e["type"] == "arrow"]) == 4
        wait = next(e for e in by_id.values() if e.get("text") == "Wait")
        loop = by_id[wait["containerId"]]
        assert loop["startBinding"]["elementId"] == loop["endBinding"]["elementId"] == "B"
        assert wait["x"] > by_id["B"]["x"] + by_id["B"]["width"]
        before = convert_to_mermaid(graph)
        assert 'A -->|"Retry"| B' in before
        assert convert_to_mermaid(scene(before)).count(" -->") == 4

        for source, labels in [
            ("sequenceDiagram\nUser->>API: Submit\nAPI-->>User: Done", {"User", "Submit", "Done"}),
            ("stateDiagram-v2\n[*] --> Draft\nDraft --> Posted", {"Draft", "Posted"}),
            ("classDiagram\n Animal <|-- Duck", {"Animal", "Duck"}),
            ("graph BT\nsubgraph team[Alpha]\n A-->B\nend\nB-->C", {"Alpha", "A", "B", "C"}),
        ]:
            first = scene(source)
            assert first == scene(source)
            assert {e.get("text") for e in first["elements"]} >= labels


def test_subgraph_heading_cannot_steal_a_real_nodes_id(tmp_path):
    source = "flowchart LR\n subgraph sub[Subgraph]\n A-->B\n end\n sub__title[Heading]-->A"
    result = run(tmp_path, FORWARD, "-", "-o", "collision.excalidraw", stdin=source, ok=False)
    assert "duplicate" in result.stderr.lower() and not list(tmp_path.iterdir())


def test_changing_theme_matches_importing_in_that_palette():
    catalog = load_theme_catalog()
    with editor_page(convert=True) as page:
        def imported(name):
            return page.evaluate(
                'theme => DiagramTools.fromMermaid("flowchart LR; A([Start]) -->|Yes| B{Ready?}", theme)',
                asdict(catalog.get_theme(name)),
            )

        def colors(scene):
            return {e["id"]: (e["strokeColor"], e["backgroundColor"]) for e in scene["elements"]}

        source = imported("default")
        for name in catalog.themes:
            rendered = apply_theme(deepcopy(source), catalog, name)
            direct = imported(name)
            assert colors(rendered) == colors(direct), name
            assert colors(apply_theme(direct, catalog, "default")) == colors(source), name

        def sequence(name):
            return page.evaluate(
                'theme => DiagramTools.fromMermaid("sequenceDiagram\\n A->>B: Hello", theme)',
                asdict(catalog.get_theme(name)),
            )

        assert colors(apply_theme(sequence("solarized-light"), catalog, "default")) == colors(sequence("default"))
