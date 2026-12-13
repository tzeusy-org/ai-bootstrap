# /// script
# requires-python = ">=3.11"
# dependencies = ["pytest"]
# ///
"""Test the public route, bundled assets and checked-in example."""

import json
import os
import subprocess
from pathlib import Path
from xml.etree import ElementTree

SKILL = Path(__file__).resolve().parents[1]
DESIGN = SKILL.parents[1]
ROOT = DESIGN.parents[2]


def test_exactly_one_diagram_workflow_in_installed_design_router():
    result = subprocess.run(
        ["bash", ROOT / "scripts/link-ai-skills.sh", "--repo-catalog-manifest", ROOT],
        capture_output=True, check=True,
    )
    catalog = {item["name"]: ROOT / item["source"] for item in json.loads(result.stdout)["skills"]}
    assert catalog["th-design"] == DESIGN
    assert SKILL.name not in catalog
    assert [p for root in catalog.values() if (p := root / "subskills" / SKILL.name).is_dir()] == [SKILL]
    assert f"({SKILL.relative_to(DESIGN)}/SKILL.md)" in (DESIGN / "SKILL.md").read_text()
    assert "excalidraw-diagram" not in (catalog["th-engineering"] / "SKILL.md").read_text()


def test_generated_epic_report_routes_diagrams_to_design(tmp_path):
    # Exercise the live bd show response shape without reading a tracker.
    bd = tmp_path / "bd"
    bd.write_text("""#!/bin/sh
case "$1" in
  show) echo '[{"id":"demo-123","title":"Demo","issue_type":"epic"}]' ;;
  children) test "${FAIL_CHILDREN:-}" != 1 || exit 1
    echo '[{"id":"demo-124","title":"Retry","status":"open","issue_type":"bug"}]' ;;
  *) exit 1 ;;
esac
""")
    bd.chmod(0o700)
    scaffold = DESIGN.parent / "th-projects/subskills/project-direction/scripts/epic-report-scaffold.sh"
    command = ["bash", scaffold, "demo-123", tmp_path]
    env = {**os.environ, "PATH": str(tmp_path) + os.pathsep + os.environ["PATH"]}
    report = tmp_path / "docs/reports/demo-123-demo.md"
    assert subprocess.run(command, capture_output=True, env={**env, "FAIL_CHILDREN": "1"}).returncode != 0
    assert not report.exists()
    subprocess.run(command, check=True, capture_output=True, env=env)
    assert "/th-design (excalidraw-diagram)" in report.read_text() and "| bug |" in report.read_text()
    report.write_text("saved edits")
    assert subprocess.run(command, capture_output=True, env=env).returncode != 0
    assert report.read_text() == "saved edits"


def test_pinned_assets_have_one_rebuild_path():
    viz = SKILL.parent / "viz"
    recipe = viz / "scripts/refresh_vendor.sh"
    versions = json.loads((viz / "assets/vendor/versions.json").read_bytes())
    assert str(recipe.relative_to(ROOT)) in (ROOT / "scripts/refresh.sh").read_text()
    for name, version in versions.items():
        assert version in recipe.read_text(), name
    assert not list((SKILL / "references/vendor").glob("*.mjs"))


def test_checked_in_outputs_show_the_same_decision():
    folder = SKILL / "tests/output"
    scene = json.loads((folder / "skill-workflow.excalidraw").read_bytes())
    by_id = {item["id"]: item for item in scene["elements"]}
    label = next(e for e in by_id.values() if e.get("text") == "No")
    edge = by_id[label["containerId"]]
    assert edge["startBinding"]["elementId"] == "check" and edge["endBinding"]["elementId"] == "revise"
    assert 'check -->|"No"| revise' in (folder / "skill-workflow.mmd").read_text()
    for theme in ("default", "midnight"):
        svg = ElementTree.parse(folder / f"skill-workflow-{theme}.svg").getroot()
        colors = json.loads((SKILL / f"references/themes/{theme}.json").read_bytes())
        assert svg.find("{*}rect").get("fill") == colors["background"]
        assert "Layout clear?" in "".join(svg.itertext())
