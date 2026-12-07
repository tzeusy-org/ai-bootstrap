# Bootstrapping Project Shape

How to establish a project's shape from scratch: the minimal shape first, then
one pillar at a time as failures call for them.

## Prerequisites

- A project with a clear purpose (even if only in the founder's head)
- Optionally, subagents for independent review

## Dispatch Principle

Draft **in the bootstrap owner's session**. That session already holds the interview, so it keeps the cache warm and keeps the human's own language (see `th-projects/references/token-efficiency.md` → "Cache-first execution"). Dispatch a subagent only when a pillar's *investigation* (large-repo topology, RFC code archaeology) would flood the owner's context, and never to a general worker carrying other pillar context. Review is different: it stays independent and fresh-context.

## Step 1: The one-page vision (about/heart-and-soul/vision.md)

**Goal**: capture what the project believes, in one page (~75-150 lines).

1. **What is this?** — one paragraph thesis statement
2. **What is this NOT?** — 3-5 explicit non-goals; prevents scope creep
3. **Non-negotiable rules** — a few numbered principles the code must embody. Where a check can hold a rule, end it with ``Enforced by: `path/to/check` ``; a rule that only settles decisions needs no marker
4. **What v1 ships and defers** — explicit lists, a rationale per deferral
5. **Success criteria** — how do you know this project is working?

Split out `v1.md` or a domain file (`security.md`, `failure.md`) only when the vision outgrows one page and that domain has principles worth codifying.

## Step 2: Specs alongside behavior (openspec/)

**Goal**: testable requirements for the behavior being built now.

- Write a requirement with, or shortly before, the code and test that exercise it. Do not spec weeks ahead of code, and never for work that is on hold.
- One spec file per domain. Each requirement has normative text (SHALL/MUST), an `ID`, a `Source` (a doctrine rule is enough when no RFC exists), a scope tag, and WHEN/THEN scenarios. Format: `th-projects/references/spec-format.md`.
- Keep a requirement to the sentence or two the format asks for. A requirement that needs paragraphs is several requirements or a design decision.
- A test cites each requirement's `ID`. Check with `uv run <th-projects>/scripts/spec-trace-check.py <repo-root>`.

That is a complete shape. Stop here until a trigger below fires.

## Adding a pillar on its trigger

Add a pillar when its failure has been observed, not in anticipation. Write the failure on a `Trigger:` line in the pillar's `README.md`; the scanner reports pillars without one.

| Pillar | Add it when | Start with |
|--------|-------------|------------|
| Design contracts (`about/legends-and-lore/`) | A decision is hard to reverse or crosses components: a wire format or protocol, a performance budget, a shared state machine | One RFC for that decision, numbered `0001`, citing the doctrine rule it serves. Not an RFC per subsystem |
| Topology (`about/lay-and-land/`) | Agents or contributors keep misplacing components, or integration between subsystems stops being obvious | `components.md`: what exists and who owns what. Add `data-flow.md` or `deployment.md` when those specifically are getting lost |
| Engineering standards (`about/craft-and-care/`) | Review keeps re-arguing the same quality question, or the project needs to deviate from the default bar | `engineering-bar.md` pointing at `/th-engineering`'s engineering bar and recording only the deviations. Keep it standards-level: runbooks and CI recipes live elsewhere |

Every other decision is made in the code review or the spec change that needs it, and recorded nowhere else. Pillar guides (`pillar-*.md`) cover structure and craft once a pillar exists.

## Local Skills

**Goal**: Make the knowledge navigable by LLM agents, at one catalog entry.

### Step 1: Create the doctrine superskill directories

```bash
mkdir -p .claude/skills/doctrine/subskills/{heart-and-soul,spec-and-spine}   # plus one per added pillar
# Repeat for .codex/skills/ and .gemini/skills/ if needed (or symlink them to .claude/skills)
```

The router at `.claude/skills/doctrine/SKILL.md` is the only file whose frontmatter reaches the
agent's global catalog; the pillar navigators are package-local and load on demand.

### Step 2: Write SKILL.md for the router and each pillar

**Preferred:** Run `shape-init.sh --skills-only --pillars=<those present>` which generates correctly-formatted skills automatically.

**If writing manually:** Every SKILL.md **MUST** start with YAML frontmatter (`---` delimiters, `name` + `description`). Without it, loaders silently reject the file. Manual pillar skills **MUST** follow `agentskills.io` + `/skill-creator` best practices: trigger-oriented description, concise body, index/router structure (don't copy whole docs in). Use the templates in `references/local-skill-templates.md`, customize index tables with your actual files/domains, fan deeper guidance into `references/`/`scripts/` linked from `SKILL.md` with explicit "read when..." cues. Before calling a generated package done, run `/th-engineering` (skill-standards) as the review bar for trigger quality, grounding, metadata, progressive discovery.

### Step 3: Validate format

Run `shape-scan.sh` and check that the router and each installed pillar subskill show `[VALID]` frontmatter, and that it reports `DOCTRINE_LAYOUT=SUPERSKILL`. Fix any `[INVALID]`, `[INCOMPLETE ROUTER]`, or `[LEGACY LAYOUT]` finding before committing.

### Step 4: Run package self-checks

Before relying on the scaffold, run:

```bash
bash <skill-path>/scripts/shape-scan.sh [project-root]
bash <skill-path>/scripts/self-test.sh
```

Interpret the scan using `references/maturity-rubric.md`: act on `EXECUTABLE_SHAPE`, not on the pillar count.

### Step 5: Review customized skills

Run `/th-engineering` (skill-standards) on the whole `doctrine` package after replacing placeholders or adding support files — it validates router/subskill layout as well as each SKILL.md. Especially important for `heart-and-soul`-style doctrine skills — easy to bloat into document dumps instead of navigation layers.

### Step 6: Test navigation

Start a new LLM session, try tasks that should trigger each skill, verify the agent finds the right files.

## Common Mistakes

- **Scaffolding all five pillars up front** — each pillar is added on its trigger; an absent pillar is a correct state.
- **Specs before a vision** — requirements with no grounding get challenged endlessly. One page of vision first.
- **Specs far ahead of code** — they go stale before anything exercises them.
- **An RFC for an easy decision** — if it is cheap to reverse and stays inside one component, decide it in the change.
- **Smuggling standards into doctrine** — when a quality rule starts recurring in review, that is the `craft-and-care` trigger.
- **Copying templates verbatim** — the templates are starting points. Heavy customization is expected.
