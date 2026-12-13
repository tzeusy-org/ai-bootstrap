#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = []
# ///
"""Self-test for audit_skill.py against the checked-in adversarial fixtures.

Runs the audit as a subprocess on tests/fixtures/* and asserts that each
deliberate defect is reported (and that exemptions stay silent). Finishes by
auditing the skill-standards package itself in --strict mode, which must PASS.

Usage:
  uv run tests/run_tests.py

Exit codes: 0 = all assertions hold, 1 = at least one failed.
"""

from __future__ import annotations

import datetime
import json
import os
import subprocess
import sys
import tempfile
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKAGE = HERE.parent
AUDIT = PACKAGE / "scripts" / "audit_skill.py"
FIXTURES = HERE / "fixtures"

failures: list[str] = []


def run_audit(*args: str) -> subprocess.CompletedProcess:
    return subprocess.run(
        ["uv", "run", str(AUDIT), *args],
        capture_output=True, text=True,
    )


def check(cond: bool, msg: str) -> None:
    print(f"{'ok  ' if cond else 'FAIL'} {msg}")
    if not cond:
        failures.append(msg)


def creator(script: str, *args) -> subprocess.CompletedProcess:
    scripts = PACKAGE.parent / "skill-creator" / "scripts"
    return subprocess.run(["uv", "run", str(scripts / script), *args],
                          capture_output=True, text=True)


def check_frontmatter(root: Path) -> None:
    skill = root / "sample"
    skill.mkdir()
    for fields in (
        "{}", "name: 123", "description: [bad]", "description: '  '",
        "metadata: wrong", "metadata: []", "metadata: {status: [draft]}",
        "metadata: {authors: [{}]}", "metadata: {last_reviewed: 2025-13-01}",
        "metadata: {owner: false}", "metadata: {last_reviewed: {}}",
        "name: other\nname: sample", "metadata: {status: stale, status: active}",
        "metadata: {<<: {status: active}, <<: {owner: test}}",
    ):
        lines = [] if fields == "{}" else [
            line for line in ("name: sample", "description: Useful")
            if not fields.startswith(line.split(":")[0] + ":")
        ]
        (skill / "SKILL.md").write_text("\n".join(["---", *lines, fields, "---", ""]))
        result = run_audit(str(skill), "--json")
        check(result.returncode == 1 and bool(json.loads(result.stdout)["packages"][0]["errors"]),
              f"structured error for {fields}")
    (skill / "SKILL.md").write_text("---\n<<: [{name: sample}, {description: Useful}]\n---\n")
    check(run_audit(str(skill)).returncode == 0, "one merge key may compose distinct fields")
    for opening, closing in (("---bad", "---"), ("---", "---bad"), ("---", "---")):
        (skill / "SKILL.md").write_text(
            f"{opening}\nname: sample\ndescription: >\n  First --- part\n  and second.\n{closing}\n"
        )
        expected = 0 if opening == closing else 1
        audit = run_audit(str(skill))
        quick = creator("quick_validate.py", skill)
        check(audit.returncode == quick.returncode == expected and "Traceback" not in quick.stderr,
              f"folded YAML with delimiters {opening}, {closing} has matching verdicts")


def check_creator(root: Path) -> None:
    base = root / "drafts"
    for name in ("../escape", "a/b", "two--parts", str(root / "outside"), "a" * 65):
        result = creator("init_skill.py", name, "--path", base)
        check(result.returncode == 1 and not base.exists() and not (root / "outside").exists(),
              f"refuses unsafe or invalid name {name!r} before creating directories")

    skill = base / "on"
    check(creator("init_skill.py", "on", "--path", base).returncode == 0,
          "scaffolds a YAML-sensitive slug")
    helper = subprocess.run(["uv", "run", skill / "scripts/example.py"], capture_output=True)
    check(helper.returncode == 0, "generated example runs via uv")
    md = skill / "SKILL.md"
    original = md.read_text()
    check(creator("init_skill.py", "on", "--path", base).returncode == 1 and md.read_text() == original,
          "preserves an existing draft")
    check(creator("package_skill.py", skill, root).returncode == 1 and not (root / "on.zip").exists(),
          "unfinished template cannot ship")
    md.write_text(original.replace("TODO describe", "Use to describe")
                  .replace('"TODO"', '"example"', 2)
                  .replace('"TODO"', f'"{datetime.date.today()}"'))
    check(run_audit(str(skill), "--strict").returncode == 0, "completed example passes strict audit")
    reference = skill / "references/api_reference.md"
    check(creator("package_skill.py", skill, root).returncode == 1, "missing manifest links block shipping")
    manifest = ["--include", "scripts/example.py", "--include", "references/api_reference.md",
                "--include", "assets/example_asset.txt"]
    (skill / ".private").write_text("hidden")
    (skill / "notes").write_text("unlisted")
    (skill / "linked").symlink_to(reference)
    (skill / "alias").symlink_to(reference.parent)
    os.link(skill / "notes", skill / "hard")
    archive = root / "on.zip"
    for entry in (".private", "linked", "alias/api_reference.md", "hard", "../outside", str(md)):
        result = creator("package_skill.py", skill, root, *manifest, "--include", entry)
        check(result.returncode == 1 and not archive.exists(), f"rejects manifest entry {entry}")
    outside_md = root / "private.md"
    md.rename(outside_md)
    md.symlink_to(outside_md)
    result = creator("package_skill.py", skill, root, *manifest)
    check(result.returncode == 1 and not archive.exists(), "rejects linked SKILL.md")
    md.unlink()
    outside_md.rename(md)
    (root / "inside").symlink_to(skill)
    result = creator("package_skill.py", skill, root / "inside/dist", *manifest)
    check(result.returncode == 1 and not (skill / "dist").exists(), "rejects redirected in-tree output")
    result = creator("package_skill.py", skill, root, *manifest)
    check(result.returncode == 0, "packages reviewed files")
    with zipfile.ZipFile(archive) as bundle:
        check(sorted(bundle.namelist()) == sorted(f"on/{name}" for name in ["SKILL.md", *manifest[1::2]])
              and bundle.read("on/SKILL.md") == md.read_bytes(), "only manifest files and SKILL.md ship")
    archive.write_bytes(b"existing")
    result = creator("package_skill.py", skill, root, *manifest)
    check(result.returncode == 1 and archive.read_bytes() == b"existing", "preserves existing output")


def check_staged_links(root: Path) -> None:
    router = root / "router"
    child = router / "subskills" / "child"
    sibling = router / "subskills" / "sibling"
    for directory in (child, sibling):
        directory.mkdir(parents=True)
    header = "---\nname: {}\ndescription: Useful\n---\n"
    (router / "SKILL.md").write_text(header.format("router") +
        "[child](subskills/child/SKILL.md) [sibling](subskills/sibling/SKILL.md)")
    (sibling / "SKILL.md").write_text(header.format("sibling"))
    manifest = ["--include", "subskills/child/SKILL.md", "--include", "subskills/sibling/SKILL.md"]
    outside = root / "unlisted.md"
    outside.write_text("unlisted")
    for target in (str(outside), "../../../", "../../../unlisted.md"):
        (child / "SKILL.md").write_text(header.format("child") + f"[link]({target})")
        check(run_audit(str(router)).returncode == 0, "ordinary audit permits existing repository links")
        result = creator("package_skill.py", router, root, *manifest)
        check(result.returncode == 1 and "outside the package" in result.stdout
              and not (root / "router.zip").exists(), f"blocks escaping staged subskill link {target}")
    (child / "SKILL.md").write_text(header.format("child") + "[link](../sibling/SKILL.md)")
    check(creator("package_skill.py", router, root, *manifest).returncode == 0,
          "staged subskill can reference a sibling in its router")

    adapter = router / "agents/openai.yaml"
    adapter.parent.mkdir()
    for content in ("interface: [SENTINEL}\n",
                    "interface: {display_name: SENTINEL, display_name: Other}\n",
                    "interface: {<<: {display_name: SENTINEL}, <<: {short_description: Other}}\n"):
        adapter.write_text(content)
        result = run_audit(str(router))
        check(result.returncode == 1 and "agents/openai.yaml is invalid YAML at line 1, column" in result.stdout
              and "SENTINEL" not in result.stdout + result.stderr,
              "invalid or ambiguous adapter gives location without raw YAML")


def main() -> int:
    # --- broken-skill: standard-package defects ---
    res = run_audit(str(FIXTURES / "broken-skill"))
    out = res.stdout
    check(res.returncode == 1, "broken-skill exits 1")
    check("name 'Broken_Skill' is not lowercase" in out, "bad name casing is an ERROR")
    check("description contains placeholder text" in out, "placeholder description is an ERROR")
    check("links to missing file './references/nope.md'" in out, "broken link is an ERROR")
    check("scripts/run_thing.py lacks PEP 723" in out, "top-level script without PEP 723 is an ERROR")
    check("scripts/pkg/nested_main.py lacks PEP 723" in out, "nested __main__ script without PEP 723 is an ERROR")
    check("__init__.py lacks PEP 723" not in out, "__init__.py is exempt from PEP 723")
    check("library_module.py lacks PEP 723" not in out, "nested library module is exempt from PEP 723")
    check("references/orphan.md is never linked" in out, "orphan reference is a WARN")
    check("scripts/run_thing.py is never linked" in out, "orphan top-level script is a WARN")
    check("assets/orphan-asset.txt is never linked" in out, "orphan asset is a WARN")
    check("deep-chain.md is linked only transitively" in out, "deep reference chain is a WARN")
    check("unexpected top-level directory tests/" not in out, "tests/ is an accepted directory")
    check("unexpected top-level directory evals/" not in out, "evals/ is an accepted directory")

    # --- broken-superskill: router and subskill defects ---
    res = run_audit(str(FIXTURES / "broken-superskill"))
    out = res.stdout
    check(res.returncode == 1, "broken-superskill exits 1")
    check("no routing-table link to subskills/sub-b/SKILL.md" in out,
          "fence-only mention of a subskill does not count as routing")
    check("no routing-table link to subskills/sub-a/SKILL.md" not in out,
          "markdown-linked subskill passes the routing check")
    check("duplicates broken-superskill/subskills/sub-a" in out, "duplicate subskill name is an ERROR")

    # --- batch + JSON over the fixtures root ---
    res = run_audit("--all", str(FIXTURES), "--json")
    check(res.returncode == 1, "--all over fixtures exits 1")
    try:
        report = json.loads(res.stdout)
        check(report["status"] == "FAIL", "JSON status is FAIL")
        check(sorted(p["name"] for p in report["packages"]) == ["broken-skill", "broken-superskill"],
              "JSON discovers exactly the two fixture packages")
    except (json.JSONDecodeError, KeyError) as exc:
        check(False, f"--json output parses: {exc}")

    with tempfile.TemporaryDirectory() as tmp:
        check_frontmatter(Path(tmp))
        check_creator(Path(tmp))
        check_staged_links(Path(tmp))

    # --- the package itself must hold its own bar ---
    res = run_audit(str(PACKAGE), "--strict")
    check(res.returncode == 0, "skill-standards itself passes --strict")

    print(f"\n{len(failures)} failure(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
