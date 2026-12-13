# Snapshot flows

Maintain this catalog when a flow changes, appears or disappears. Record
its source, operation and verification. Keep static probes aligned with
the doctor and document what still needs a separate check.

## Skill links and Codex projections

Check that the intended installation uses the selected ai-bootstrap
checkout. Inspect tracked and untracked changes and inventory collisions.
Preserve manual links and changes to generated files. Confirm external
roots are intentional. If unclear, stop before relinking.

For the default refresh use only the focused linker from that checkout.

```bash
bash scripts/link-ai-skills.sh "$PWD"
```

Compare the selected names and targets from the linker’s read-only
`--catalog-manifest "$PWD"` mode against .claude/skills, .gemini/skills,
.gemini/antigravity/skills and .codex/skills. Compare locally, projecting
counts and mismatch types only because external roots can be private.
Direct links must resolve to the selected sources. Codex wrappers should
have one root SKILL.md with matching frontmatter and the correct
.codex-skill-projection marker and source. Check previously managed stale
entries and run the static doctor. Its structural probes alone cannot
establish parity. Exclude the managed .system tree from comparisons.

## Submodule checkout or upgrade

Before changing a selected path, inspect parent and child status, local
commits, detached HEAD, conflicts and untracked files. Preserve divergent
work. Confirm the recorded commit and intended change. To restore a
requested pin use `git submodule update --init -- "$path"` from its parent.
Only an explicit upstream upgrade warrants `git submodule update --remote -- "$path"`.
Verify child HEAD and parent gitlink diff, checking for missing, conflicted
or unexpected drift with `git submodule status --recursive`. Report any
pointer change separately. Full bootstrap can advance unrelated checkouts.

## Shell framework and plugin upgrades

For each requested clone verify a clean worktree, correct upstream and
local history before `git pull --ff-only`. Compare revisions and check
syntax in isolation. Interactive startup loads private code and requires
separate authorization.

## Shared diagram browser bundles

Only a requested upstream upgrade warrants `bash scripts/refresh.sh` from
ai-bootstrap. Inspect the script and affected paths for local changes first.
Verify the bundles and version metadata under `th-design/subskills/viz/assets/vendor/`
together. Exercise Mermaid conversion, rendering and an edit in both the
portable HTML and the file-backed viz page.

## Beads export

The database owns issue state. Its automatic passive export needs no
manual refresh. Do not push or pull Dolt over Git. Run database diagnostics
only as a separate authorized operation.
