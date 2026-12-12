# ai-bootstrap

Portable AI assistant configs and shared skills for [Claude Code](https://docs.anthropic.com/en/docs/claude-code), [Codex](https://github.com/openai/codex), [Gemini CLI](https://github.com/google-gemini/gemini-cli), and [OpenCode](https://github.com/opencode-ai/opencode).

The current operating model is **skills-first**, not `agents/`-first. Shared workflows live in `skills/` and are mirrored into each tool's native skills directory. For day-to-day execution, the primary path is the Beads workflow under `skills/personal/`, inside `th-projects`: `beads-sprint` (`/th-projects sprint`) with `beads-worker` and `beads-pr-reviewer-worker` as its subworkers.

## What This Repo Optimizes For

- One shared skill library that can be consumed by multiple CLI agents.
- Tool-native configs under `.claude/`, `.codex/`, and `.gemini/`.
- Beads-backed work management with explicit workflows instead of ad hoc TODOs.
- Isolated implementation via worktrees and PR-review follow-up via dedicated review workers.
- Five-pillar repository self-knowledge under `about/` plus `openspec/` so both humans and agents can navigate the source of truth.

## Structure

```text
.claude/           # Claude Code config and linked skill entrypoints
.codex/            # Codex config, prompts, rules, and linked skill entrypoints
.gemini/           # Gemini CLI + Antigravity CLI (agy) config, hooks, linked skills
opencode/          # OpenCode config
skills/            # Canonical shared skill library
skills/personal/   # Primary home of Beads and project workflow skills
agents/            # Older agent prompts kept for reference / selective reuse
about/             # Five-pillar project-shape docs for doctrine, contracts, topology, and standards
openspec/          # Normative repository-shape requirements and change records
projects/          # Independently shaped product offerings with product-local authority
scripts/           # Helper scripts used by the ai-bootstrap setup
```

`agents/` still exists, but it is no longer the center of the system. Treat it as legacy/reference material unless you have a specific reason to use one of those prompts.

`projects/` is not part of the shared-skill mirror or installation flow. Its
[`README.md`](projects/README.md) lists each offering; start an offering from
its own `about/README.md`, whose product shape and child OpenSpec change govern
product behavior.

Global session instructions live in [`generalized-AGENTS.md`](generalized-AGENTS.md).
Both `.claude/CLAUDE.md` and `.codex/AGENTS.md` symlink to this shared,
tool-neutral file; the installed tool homes inherit these links. Keep repository
notes in the root `AGENTS.md`, not in global session guidance.

## Skills Layout And Provenance

The `skills/` tree is intentionally split by ownership:

- `skills/personal/` is the layer built and maintained by me.
- These are the primary place for custom workflow logic, project-shaping methods, and Beads execution patterns.
- Some personal skills are original; some are maintained forks adapted to my workflow. `skills/personal/th-engineering/subskills/excalidraw-diagram/` is an example of that pattern; `th-engineering/subskills/receiving-code-review/` (forked from `obra/superpowers`) and `th-engineering/subskills/skill-creator/` (forked from `anthropics/skills`) are others.

Everything else under top-level `skills/` should be treated as upstream-derived material:

- Some directories are checked out as git submodules from open source upstreams.
- The current submodules are `skills/archive/Skill_Seekers`,
  `skills/archive/anthropic-skills`, `skills/archive/notebooklm-skill`,
  `skills/archive/mattpocock-skills`, and
  `.claude/plugins/marketplaces/claude-plugins-official`.
- Every other non-`personal/` skill directory is a vendored copy of an open source skill or skill bundle.

In practice, that means:

- If the workflow is specific to my operating model but would work on anyone's machine, it belongs in `skills/personal/`.
- If a skill depends on a particular host, tailnet, service, or identity, it does not belong in this public repo. Keep it in a private skill root and join it through [private skill roots](#private-skill-roots).
- If a top-level skill came from upstream, prefer updating from upstream or forking intentionally instead of casually rewriting the vendored copy.
- Tool-specific skill directories under `.claude/skills`, `.codex/skills`, and `.gemini/skills` are generated runtime views of this source tree, not the source of truth. Claude and Gemini use direct directory links. Codex uses a shallow generated wrapper per root skill because it recursively discovers `SKILL.md` files through directory symlinks; each wrapper keeps the root frontmatter and points back to the canonical source before use.

## Primary Workflow

### 1. Shared skills are canonical

Each root skill lives in `skills/<name>/SKILL.md` or `skills/personal/<name>/SKILL.md`. The included `scripts/link-ai-skills.sh` installer discovers those roots while pruning `subskills/` and `archive/`; `~/.dotfiles/bootstrap.sh` calls that script on dotfiles-managed machines:

- `~/.claude/skills/`, `~/.gemini/skills/`, and `~/.gemini/antigravity/skills/` receive direct source-directory symlinks.
- `~/.codex/skills/` receives shallow, generated wrapper directories. The wrapper's `SKILL.md` is catalog metadata plus an instruction to read the canonical source; it deliberately contains no `subskills/` tree.

The generated namespace is flattened by root directory basename. Provenance and ownership should always be reasoned about from the canonical `skills/` source directory, not from a tool runtime view.

For a read-only inventory of public sources, run
`bash scripts/link-ai-skills.sh --repo-catalog-manifest "$PWD" | jq -r '.skills[].name'`
from the repository root. This mode omits extra roots and the external HUD.
Use `--catalog-manifest` only when you need the full local view. Its output
can include private paths.

### 2. Beads drives execution

The main personal workflow is:

1. Use `beads-writer` or normal `bd` commands to shape finite accepted outcomes.
2. A `beads-sprint` session (`/th-projects sprint`) claims one epic, delivers
   it with up to four subworkers through review and landing, then releases its
   claims and exits. Start more sessions for more epics.
3. Deliver coherent packages: several existing tracking beads can share one
   isolated worktree, branch, PR and independent review record. Preserve each
   member's acceptance and closure; partial foundations leave the outcome open.
4. `beads-pr-reviewer-worker` reviews in its own worktree and sends findings
   directly to the same implementation owner. Ordinary corrections keep ownership.
5. Beads sharing a `package:<name>` label are admitted as one unit; a PR is
   split only for the reasons the delivery model lists.

The [canonical delivery model](skills/personal/th-projects/references/delivery-model.md)
defines branch/session tradeoffs, claims, packets, evidence reuse and recovery.
A single admission queue prioritizes reviews and existing-owner corrections before
new packages. Parked owners retain claims and sessions while freeing execution capacity.
Default to frequent bounded integration to main; milestone integration branches
require a concrete reason and repository permission. Required review/CI/queue and
owner authorization remain binding. No live fleets are restarted by updating skills.

### 3. Planning lives in skills too

Related personal workflow skills include:

- `th-projects` — superskill routing to `project-shape` (doctrine/spec/topology setup), `project-feature-request` (feature request → spec delta), `project-review` (repo health audits), `spec-concretization` (bidirectional spec↔code reconciliation), and `project-direction` (spec-driven prioritization)
- `about/craft-and-care/` for this repository's own execution-quality bar (in-repo sessions are routed there by `CLAUDE.md`/`AGENTS.md`)

## Quick Start

When this repository is managed as `~/.dotfiles/ai-bootstrap`, use the dotfiles bootstrap script. It links the tool homes and regenerates their skill views:

```bash
cd ~/.dotfiles
./bootstrap.sh
```

To refresh only the skill views without the rest of bootstrap, run
`~/.dotfiles/ai-bootstrap/scripts/link-ai-skills.sh ~/.dotfiles/ai-bootstrap`.
Do not replace Codex's generated wrappers with direct directory symlinks: that
would reintroduce nested subskills into Codex's catalog.

### Antigravity CLI (agy)

agy shares the `~/.gemini` link. It reads skills from `~/.gemini/skills`
(already linked), hooks from `.gemini/config/hooks.json` (tracked: a
SessionStart hook injects `bd prime` via `.gemini/hooks/bd-prime.sh`), and
writes runtime state to `.gemini/antigravity-cli/` and the rest of
`.gemini/config/`, which are gitignored.

agy rewrites `~/.gemini/antigravity-cli/settings.json` on every start (non-default
values only, plus sign-in state), so it is not linked. `.gemini/agy-settings.json`
holds the keys we manage; `scripts/sync-agy-settings.sh` merges them in (tracked
keys win, `permissions` arrays are unioned) and prints `changed`/`unchanged`.
Track only non-default values, or every run reports `changed`. `agentMode` is
left at its default, `auto`.

### MCP servers

`mcp-servers.tsv` lists `name<TAB>url` remote MCP servers. Run
`scripts/sync-mcp.sh` to register any missing ones with every installed
`claude`, `codex`, `gemini` and `agy` CLI (idempotent; existing entries are
kept). agy ignores `settings.json` and reads `~/.gemini/config/mcp_config.json`
(remote servers use `serverUrl`); that file is generated, so it is gitignored.
Log in manually on first use. To support another agent (e.g. pi), add an
`add_<tool>` function to the script and list it in its loop.

For a standalone installation, clone this repository recursively, generate its
skill views, then link the tool homes:

```bash
git clone --recursive https://github.com/tzeusy-org/ai-bootstrap.git
cd ai-bootstrap
./scripts/link-ai-skills.sh "$(pwd)"
ln -sfn "$(pwd)/.claude" "$HOME/.claude"
ln -sfn "$(pwd)/.codex" "$HOME/.codex"
ln -sfn "$(pwd)/.gemini" "$HOME/.gemini"
mkdir -p "$HOME/.config"
ln -sfn "$(pwd)/opencode" "$HOME/.config/opencode"
```

This repo is intended to work standalone. Do not assume an enclosing parent repo or nested prefixes for local paths; the source of truth is this repository root, and the destination is the corresponding path under `$HOME`.

### Optional user-scope HUD installation

On Linux/WSL, after linking the standard tool homes to this checkout, run:

```bash
./scripts/install-tze-hud.sh /path/to/tze-hud
```

The argument must be the tze-hud repository root on its `main` branch, with
the stdio adapter and both product skills present. Requires Bash, Git,
Python 3, jq, and at least one installed `claude`, `codex`, or `gemini` CLI.
The installer registers missing user-scope `tze-hud` MCP entries using that
checkout's real Python stdio adapter. Pair separately using tze-hud's own
instructions; no endpoint, PSK, or authentication material is supplied here.

It also adds `th-hud-publish` and `hud-projection` to the generated catalogs:
Claude/Gemini use direct links and Codex uses shallow wrappers pointing back
to the product's canonical `SKILL.md`. These are deliberately enabled external
product capabilities, not copies of ai-bootstrap workflows or repository
navigation skills. Their instructions and adapter remain owned by tze-hud.

The selected absolute path is stored in ignored `.tze-hud-repo`; ordinary
`link-ai-skills.sh` refreshes retain it. `TZE_HUD_REPO` explicitly overrides
that selection for a refresh. Catalog manifests mark these entries `external`.
Missing sources, a non-main source, and unmanaged name collisions fail rather
than silently dropping or replacing skills. Keep the selected checkout at
that location on main; moving/removing it requires deliberate link cleanup
and reinstalling. With no selection, the ordinary shared catalog is unchanged.

Existing MCP entries are kept and reported for verification; registration
does not prove an existing entry points to this checkout. Inspect/correct
that entry using the client's MCP controls before relying on it. Registration
failures propagate, but earlier client/catalog changes are not rolled back;
resolve the failure and rerun. Custom tool-home locations are not supported
by this installer. After pairing and restarting the client, open a **fresh
authenticated Claude session outside tze-hud** and confirm it lists all five
HUD tools. Fixture tests prove installation mechanics; they do not prove
live discovery, connectivity, or Windows acceptance.

To verify the installer without touching installed clients:

```bash
python3 tests/test_tze_hud_install.py
bash tests/link-ai-skills-test.sh
```

### Private skill roots

Skills tied to one site (hosts, tailnet services, accounts) live in a private
repo, not here. `link-ai-skills.sh` adds each extra root's skills to the same
generated catalogs, using the same discovery rules (`subskills/`, `archive/`,
`tests/` pruned; shallowest path wins inside a root):

```bash
printf '%s\n' "$HOME/.local/share/homelab-skills" > .extra-skill-dirs
./scripts/link-ai-skills.sh "$(pwd)"
```

`.extra-skill-dirs` is ignored and lists one absolute directory per line.
`AI_SKILL_EXTRA_DIRS` (colon-separated; set but empty disables) overrides it
for one run. An extra skill whose name matches any other catalog entry fails
the run rather than shadowing it, and a missing root is an error. Links from
a root dropped since the last run (`.extra-skill-dirs.applied`) are pruned.
Catalog manifests mark these entries `external`. On homelab-managed machines
Ansible copies the homelab repo's `skills/` to that path and writes the file.

## Recommended Entry Points

- To alternate delivery and focused specs with automatic compaction checks, use `/thp autopilot --cycles 4 --until "the sample import round-trips"`. Each sprint or spec round consumes one cycle.
- Want sustained accepted-outcome delivery: run `/th-projects sprint`, once per session and epic
- Want to implement an assigned package (one or several beads) in a worktree: use `beads-worker`
- Want PR review follow-up and merge handling: use `beads-pr-reviewer-worker`
- Want to create or decompose backlog work: use `beads-writer`

## Customization

Machine-specific settings that should stay local:

- `.codex/config.toml` project entries and private absolute-path skill config
- `.gemini/settings.json` local telemetry or runtime settings
- `.gemini/installation_id`
- Any private skills you do not want in version control

## License

[MIT](LICENSE)
