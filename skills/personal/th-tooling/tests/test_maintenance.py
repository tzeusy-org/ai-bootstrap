# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Use synthetic events and private disposable homes. No real maintenance."""

import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

SUB = Path(__file__).resolve().parents[1] / "subskills"
STAMP = "2026-12-12T00:00:00Z"


class MaintenanceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.home = Path(temporary.name).resolve()
        self.bin = self.home / "bin"
        self.bin.mkdir()
        self.environment = {
            "HOME": str(self.home), "PATH": f"{self.bin}:{os.environ['PATH']}",
            "GIT_CONFIG_GLOBAL": os.devnull, "DOTFILES_DIR": str(self.home),
        }

    def invoke(self, *command, success=True):
        result = subprocess.run(command, cwd=self.home, capture_output=True, text=True,
                                env=self.environment, timeout=15)
        self.assertEqual(result.returncode == 0, success, result.stderr + result.stdout)
        self.assertNotIn("SENTINEL", result.stdout + result.stderr)
        return result.stdout

    def fake(self, name, commands):
        program = self.bin / name
        program.write_text("#!/bin/sh\n" + commands + "\n")
        program.chmod(0o755)

    def test_template_publishes_only_valid_successful_private_runs(self):
        source = (SUB / "user-run-scripts/scripts/template.sh").read_text()
        script = self.home / "handoff"
        script.write_text(source.replace("CHANGE_ME", "disk-test"))
        self.fake("df", "echo header; echo 'SENTINEL 1 456'; echo SENTINEL >&2")
        latest = self.home / ".tmp/disk-test/latest"
        if os.geteuid() == 0:
            self.invoke("bash", script, success=False)
            self.assertFalse(latest.exists())
            return
        self.invoke("bash", script)
        first = latest.resolve(strict=True)
        self.assertEqual(first.stat().st_mode & 0o777, 0o700)
        self.assertEqual((first / "summary.txt").stat().st_mode & 0o777, 0o600)
        self.assertEqual((first / "summary.txt").read_text(), "used_kib=456\n")
        self.invoke("bash", script)
        current = latest.resolve(strict=True)
        self.assertNotEqual(first, current)
        for failure in ("echo header; echo 'SENTINEL 1 789'; exit 1", "echo malformed"):
            self.fake("df", failure)
            self.invoke("bash", script, success=False)
            self.assertEqual(latest.resolve(strict=True), current)
        (self.home / ".tmp").rename(self.home / "original")
        (self.home / ".tmp").symlink_to(self.home / "original")
        self.invoke("bash", script, success=False)
        self.assertEqual(len(list(latest.parent.glob("run-*"))), 4)

    def test_doctor_fails_closed_without_startup(self):
        doctor = SUB / "refresh-snapshots/scripts/harness_doctor.sh"
        for binary in ("uv", "jq", "gh", "rg", "git"):
            self.fake(binary, "exit 0")
        for binary in ("zsh", "bd"):
            self.fake(binary, "touch unexpected")
        for tool in (".claude", ".gemini", ".gemini/antigravity", ".codex"):
            entry = self.home / "ai-bootstrap" / tool / "skills/test"
            entry.mkdir(parents=True)
            (entry / "SKILL.md").touch()
        self.invoke("bash", doctor)
        for command in ("echo SENTINEL >&2; exit 7", "echo +changed", "echo Uconflict"):
            self.fake("git", command)
            self.assertIn("FAIL  dotfiles submodules", self.invoke("bash", doctor, success=False))
        self.fake("git", "exit 0")
        (entry / "SKILL.md").unlink()
        self.assertIn("FAIL  .codex", self.invoke("bash", doctor, success=False))
        self.assertFalse((self.home / "unexpected").exists())

    def test_dotfiles_require_reviewed_regular_tracking_and_extract_names(self):
        self.invoke("git", "init", "-q")
        scanner = SUB / "dotfiles-review/scripts/definitions.py"
        folder = self.home / "to_source"
        folder.mkdir()
        (folder / "first").write_text("export DEMO=SENTINEL\nalias show=one\nexport API_TOKEN=SENTINEL\n")
        (folder / "second").write_text("alias show=two\nexport DEMO=two\n")
        (folder / "passwords").write_text("SENTINEL")
        (folder / "link").symlink_to(folder / "first")
        self.invoke("git", "add", "to_source")
        (folder / "untracked").touch()
        paths = ["to_source/first", "to_source/second"]
        output = self.invoke(sys.executable, scanner, *paths)
        self.assertIn("export DEMO to_source/first:1 to_source/second:2", output)
        self.assertIn("command show", output)
        self.assertIn("to_source/first:3", output)
        self.assertNotIn("API_TOKEN", output)
        (self.home / ".gitignore").write_text("to_source/second\n")
        for excluded in ("second", "passwords", "link", "untracked"):
            self.assertEqual(self.invoke(sys.executable, scanner, paths[0], "to_source/" + excluded,
                                         success=False), "")

    def test_linked_inputs_are_rejected_before_reading(self):
        config_reader = SUB / "config-surface-audit/scripts/config_usage.py"
        scanner = SUB / "dotfiles-review/scripts/definitions.py"
        self.invoke("git", "init", "-q")
        folder = self.home / "to_source"
        folder.mkdir()
        original = folder / "config"
        original.write_text('{"mcpServers":{"SENTINEL":{}}}')
        (folder / "hard").hardlink_to(original)
        (folder / "single").write_text(original.read_text())
        (folder / "nested").mkdir()
        (folder / "nested/config").write_text(original.read_text())
        self.invoke("git", "add", "to_source")
        (folder / "nested").rename(folder / "renamed")
        (folder / "nested").symlink_to(folder / "renamed")
        events = self.home / "events"
        events.mkdir()
        for path in ("to_source/nested/config", "to_source/hard", "to_source/config"):
            self.invoke(sys.executable, config_reader, "claude", path, events, "--as-of", STAMP, success=False)
            self.invoke(sys.executable, scanner, path, success=False)
        self.invoke(sys.executable, config_reader, "claude", folder / "single",
                    folder / "nested", "--as-of", STAMP, success=False)

    def test_config_calls_are_scoped_redacted_and_time_bounded(self):
        script = SUB / "config-surface-audit/scripts/config_usage.py"
        config = self.home / "config"
        events = self.home / "events"
        events.mkdir()
        block = {"name": "mcp__docs__find", "type": "tool_use", "input": "SENTINEL"}
        records = [
            {"type": "assistant", "message": {"role": "assistant", "content": [block]}},
            {"type": "response_item", "payload": {**block, "type": "function_call"}},
            {"type": "user", "message": {"role": "user", "content": [block]}},
        ]
        (events / "fixture.jsonl").write_text("".join(
            json.dumps(dict(record, timestamp=stamp)) + "\n"
            for record in records for stamp in (STAMP, "2023-01-01T00:00:00Z")
        ))
        for source, text in (
            ("claude", '{"mcpServers":{"docs":{"env":"SENTINEL"}},"hooks":{"Stop":["SENTINEL"]}}'),
            ("codex", '[mcp_servers.docs]\nurl="SENTINEL"'),
        ):
            config.write_text(text)
            result = json.loads(self.invoke(sys.executable, script, source, config, events, "--as-of", STAMP))
            self.assertEqual(result["mcp_calls"], {"docs": 1})
            self.assertFalse(result["coverage"]["coverage_complete"])
            config.write_text("SENTINEL")
            self.invoke(sys.executable, script, source, config, events, "--as-of", STAMP, success=False)


if __name__ == "__main__":
    unittest.main()
