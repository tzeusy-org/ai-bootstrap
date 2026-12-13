# Superskills

Choose a superskill when several coherent tasks share an entry point and
a short index can select the right one by intent, file type or symptom.
For a single workflow use references. For unrelated workflows keep their
own triggers.

## Layout

```text
package/
  SKILL.md                  # public router
  agents/openai.yaml        # optional adapter
  subskills/
    workflow-a/
      SKILL.md
      references/
      scripts/
    workflow-b/
      SKILL.md
  references/               # optional shared guidance
```

`subskills/` is a local extension to the open package format. Only the
router's frontmatter belongs in the global catalog. This repository's
`scripts/link-ai-skills.sh` prunes internal packages during discovery.
When a tool uses a generated adapter, point it to the canonical router.

## Routing

- Give every immediate subskill a row with a decision cue and a direct
  relative Markdown link. Distinguish likely collisions. State how to
  handle a mixed request or no match.
- Resolve paths from the canonical router. Select before reading bodies.
  One or two subskills usually suffice. When a row seems stale, inspect
  the candidate's complete frontmatter, including multiline fields.

```bash
PKG="$(dirname "$canonical_skill_file")"
find "$PKG/subskills" -maxdepth 2 -name SKILL.md
sed -n '1p;2,/^---$/p' "$PKG/subskills/$candidate/SKILL.md"
```

- Give each subskill a trigger-oriented description and a unique name
  matching its directory. Link its own resources directly. It must work
  from the router and selected body without hidden sibling prerequisites.
- Keep shared policy at the router or in one selected reference. Refer
  to internal workflows by name or relative link. Only public skills
  are independently invocable.

## Verification

The [package audit](../scripts/audit_skill.py) checks the router and
its internal packages together. Exercise a broad query, a focused
specialist request and a near miss. Inspect the generated catalog to
confirm only the intended entry appears. Update the routing table and
verification cases whenever subskills change.
