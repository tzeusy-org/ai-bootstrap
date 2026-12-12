#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.9"
# dependencies = ["pyyaml>=6"]
# ///
"""Create a draft skill in a new directory beneath --path."""

import argparse
import textwrap
from pathlib import Path

from quick_validate import valid_name

SKILL_TEMPLATE = """---
name: "{name}"
description: "TODO describe the task and its triggers"
metadata:
  owner: "TODO"
  authors: ["TODO"]
  status: draft
  last_reviewed: "TODO"
---

# {title}

TODO Give three realistic requests and one near miss.

## Workflow

TODO Specify prerequisites, actions, failure handling and verification.
Remove unused examples and links.

- Run the [helper](scripts/example.py) for repeatable actions.
- Load the [reference](references/api_reference.md) for detailed rules.
- Use the [asset](assets/example_asset.txt) as an output template.
"""

# Indent so uv sees only the initializer’s own metadata block.
EXAMPLE_SCRIPT = textwrap.dedent("""\
    #!/usr/bin/env -S uv run --script
    # /// script
    # requires-python = ">=3.9"
    # dependencies = []
    # ///

    if __name__ == "__main__":
        print("Example helper for {name}")
    """)


def init_skill(skill_name, path):
    if not valid_name(skill_name):
        print("Expected a lowercase slug of up to 64 letters, digits and single internal hyphens")
        return None
    try:
        root = Path(path).resolve()
        skill = root / skill_name
        if skill.is_symlink() or skill.resolve().parent != root:
            raise ValueError("Unsafe destination")
        skill.mkdir(parents=True, exist_ok=False)
        files = {
            "SKILL.md": SKILL_TEMPLATE.format(name=skill_name, title=skill_name.replace("-", " ").title()),
            "scripts/example.py": EXAMPLE_SCRIPT.format(name=skill_name),
            "references/api_reference.md": "# API reference\n\nTODO Document the interface.\n",
            "assets/example_asset.txt": "TODO Supply the template.\n",
        }
        for relative, content in files.items():
            target = skill / relative
            if target.parent != skill:
                target.parent.mkdir()
            with target.open("x", encoding="utf-8") as stream:
                stream.write(content)
        (skill / "scripts/example.py").chmod(0o755)
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"Cannot initialize skill: {exc}")
        return None
    print(f"Created draft at {skill}. Complete TODOs and customize or remove the examples.")
    return skill


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("skill_name")
    parser.add_argument("--path", required=True)
    args = parser.parse_args()
    raise SystemExit(0 if init_skill(args.skill_name, args.path) else 1)
