---
name: skill-creator
description: Use to scaffold a skill, author a reusable workflow or package a skill for distribution.
license: Complete terms in LICENSE.txt
metadata:
  owner: tze
  authors:
    - anthropics/skills (upstream)
    - Claude Fable 5.1
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Run helpers with uv inside th-engineering. They use the sibling skill-standards auditor.
---

# Skill Creator

Use for “create a skill”, “turn this process into a reusable workflow” or
“package this skill”. For review alone use [skill standards](../skill-standards/SKILL.md).

## Author

1. Identify three real requests, one near miss, expected outputs and the
   authority for domain rules. Reuse an existing workflow when it already
   owns these requests. Ask only about material gaps.
2. For new work, choose a lowercase slug of up to 64 letters, digits and
   single internal hyphens. Inspect the [initializer](scripts/init_skill.py)
   before running it from this package. Use an authorized destination.
   It creates a new child directory and refuses an existing one.

   ```bash
   uv run scripts/init_skill.py sample-skill --path ./drafts
   ```

3. Complete the draft. Describe activation in frontmatter. Record ownership,
   authors, status and the actual review date. Specify prerequisites, actions,
   stop conditions, recovery and verification in the body. Link repeatable
   helpers under `scripts/`, optional detail under `references/` and output
   templates under `assets/`. Remove unused examples and their links.
4. Inspect helpers and dependencies before testing them on disposable inputs.
   Exercise the requests and near miss. Use [quick validation](scripts/quick_validate.py)
   for the same mechanical checks as the [canonical audit](../skill-standards/scripts/audit_skill.py).
   Resolve errors and review warnings. Apply skill standards before shipping.

   ```bash
   uv run scripts/quick_validate.py ./drafts/sample-skill
   ```

## Package on request

Inspect the [packager](scripts/package_skill.py) and every intended file.
Only `SKILL.md` is implicit. List each additional file with `--include`,
including licenses, runtime dependencies and assets used indirectly.
Check for private content before inclusion. The packager checks paths
and structure, and cannot identify secrets in a file you select.

```bash
uv run scripts/package_skill.py ./drafts/sample-skill ./dist \
  --include scripts/example.py --include references/api_reference.md \
  --include assets/example_asset.txt
```

Use a stable source tree. Hidden paths, links and directories are rejected
as manifest entries. The packager audits a temporary copy of the selected
files. Keep local Markdown links relative and inside the archive. If links
fail, add missing resources or package the containing router
with its dependencies. Choose an output directory outside the source
(default current directory) on a filesystem supporting hard links.
Existing ZIPs are preserved. Inspect the resulting archive and test it
in a fresh directory before distribution.
