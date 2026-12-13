# /// script
# requires-python = ">=3.11"
# ///
"""Exercise native text and connector bindings through the public export command."""

import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "excalidraw_to_mermaid.py"


def labeled(kind, key, label, **fields):
    return [
        {"id": key, "type": kind, **fields},
        {"id": f"text-{key}", "type": "text", "containerId": key, "text": label},
    ]


def connector(key, start, end, label, **fields):
    return labeled("arrow", key, label, startBinding={"elementId": start}, endBinding={"elementId": end}, **fields)


class MermaidExportTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.source = Path(directory.name) / "scene.excalidraw"
        self.output = self.source.with_suffix(".mmd")

    def export(self, elements, *options, direction="TD", success=True):
        scene = {"type": "excalidraw", "elements": elements, "appState": {"excalidrawDiagramDirection": direction}}
        self.source.write_text(json.dumps(scene), encoding="utf-8")
        result = subprocess.run(
            [sys.executable, SCRIPT, self.source, *options], capture_output=True, text=True
        )
        self.assertEqual(result.returncode, 0 if success else 1, result.stderr)
        if not success:
            self.assertIn("ERROR:", result.stderr)
            self.assertNotIn("Traceback", result.stderr)
        self.assertEqual(json.loads(self.source.read_bytes()), scene)
        return result.stderr

    def test_distinct_bindings_preserve_direction_conditions_and_parallel_edges(self):
        wrapped = connector("both", "a-b", "a_b", "Sync\nnow", startArrowhead="arrow", endArrowhead="arrow")
        wrapped[1]["originalText"] = "Sync now"
        self.export([
            *labeled("diamond", "a-b", "Ready?", y=10),
            *labeled("ellipse", "a_b", "Run", y=20),
            *connector("yes", "a-b", "a_b", "Yes"),
            *connector("yes2", "a-b", "a_b", "Yes"),
            *connector("no", "a-b", "a-b", "No", strokeStyle="dashed"),
            *connector("back", "a-b", "a_b", "Retry", startArrowhead="arrow", endArrowhead=None),
            *wrapped,
            *connector("flat", "a-b", "a_b", "Also", startArrowhead=None, endArrowhead=None),
        ], direction="RL")
        self.assertEqual(self.output.read_text().splitlines(), [
            "flowchart RL",
            '    a_b{"Ready?"}',
            '    a_b_2(("Run"))',
            '    a_b -->|"Yes"| a_b_2',
            '    a_b -->|"Yes"| a_b_2',
            '    a_b -.->|"No"| a_b',
            '    a_b_2 -->|"Retry"| a_b',
            '    a_b <-->|"Sync now"| a_b_2',
            '    a_b ---|"Also"| a_b_2',
        ])

    def test_unbound_or_stale_connectors_never_invent_edges(self):
        warnings = self.export([
            *labeled("rectangle", "A", "Start", x=0),
            *labeled("rectangle", "B", "End", x=50),
            {"type": "line", "id": "free", "points": [[0, 0], [50, 0]]},
            *connector("dangling", "B", "deleted", "Lost"),
            *connector("crowfoot", "B", "A", "Many", endArrowhead="crowfoot_many"),
            {"id": "deleted", "type": "rectangle", "isDeleted": True},
        ])
        for key in ("free", "dangling", "crowfoot"):
            self.assertIn(key, warnings)
        self.assertEqual(self.output.read_text().splitlines(), ['flowchart TD', '    A["Start"]', '    B["End"]'])

    def test_quotes_directives_and_special_ids_stay_literal(self):
        self.export([
            {"id": "title", "type": "text", "text": "%%{init: {}}%%\nTitle", "y": -10},
            *labeled("rectangle", "end", 'A"]\r\nB --> C #34; direction LR'),
            *connector("e", "end", "end", 'x|" <b> %%{init: {}}%%'),
        ])
        result = self.output.read_text()
        self.assertNotIn("%%{init", result)
        self.assertIn('    node_end["A#34;]<br/>B --#62; C #35;34; #100;irection LR"]', result)
        self.assertIn('    node_end -->|"x#124;#34; #60;b#62; #37;#37;{init: {}}#37;#37;"| node_end', result)
        self.assertEqual(len(result.splitlines()), 4)

    def test_ambiguous_text_or_invalid_direction_fails_before_writing(self):
        nodes = labeled("rectangle", "A", "OK")
        self.export(nodes, direction="LR\nB --> C", success=False)
        self.export([*nodes, {"type": "text", "id": "second", "containerId": "A", "text": "Maybe"}], success=False)
        self.assertFalse(self.output.exists())

    def test_output_requires_explicit_replacement_and_protects_the_source(self):
        nodes = labeled("rectangle", "A", "OK")
        self.export(nodes)
        generated = self.output.read_bytes()
        self.export(nodes, "-o", self.output)
        self.output.write_text("Edited")
        self.assertIn("--force", self.export(nodes, success=False))
        self.assertEqual(self.output.read_text(), "Edited")
        self.export(nodes, "--force")
        self.assertEqual(self.output.read_bytes(), generated)
        self.export(nodes, "--force", "-o", self.source, success=False)
        link = self.output.with_name("link.mmd")
        link.symlink_to(self.output)
        self.export(nodes, "--force", "-o", link, success=False)
        self.assertTrue(link.is_symlink())


if __name__ == "__main__":
    unittest.main()
