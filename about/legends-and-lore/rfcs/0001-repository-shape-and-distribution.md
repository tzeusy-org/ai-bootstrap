# RFC 0001: Repository Shape and Distribution

**Status:** Draft
**Author:** Codex
**Date:** 2026-04-08

## Summary

This RFC defines the repository's structural contract: which directories are
canonical local shared layers, which are tool-specific facades, how assets are
distributed into local tool homes, how in-repo sessions are routed into the
canonical shape docs, and what kinds of runtime state must never be treated as
canonical source.

## Motivation

The repository already spans multiple agent runtimes and mixes shared assets
with tool-specific configuration. Without an explicit contract, contributors can
easily create silent divergence, bury source-of-truth decisions inside one
tool's prompt, or commit machine-local runtime state. This RFC operationalizes
doctrine rules 1 through 7 and provides the structural basis for the
engineering-standards pillar and in-repo shape-doc routing.

## Design

### Repository Layers

The `ai-bootstrap` harness is divided into three logical layers. Independently
shaped product offerings live alongside that harness without becoming a sixth
project-shape pillar or part of its shared-skill distribution flow:

- **Tool facades:** `.claude/`, `.codex/`, and `.gemini/` contain platform-specific prompts, settings, rules, metadata, and skill mirror surfaces; `opencode/` currently contains tool-specific config only.
- **Shared authoring layers:** `skills/` is the primary shared workflow library, `skills/personal/` is the primary local operating-model layer, `agents/` is a secondary reference corpus, and repository-level docs explain the contract.
- **Support utilities:** `scripts/` and skill-local scripts/assets provide reproducible maintenance operations such as vendored bundle refreshes.
- **Product offerings:** `projects/` holds independently shaped products. Each
  product's local `about/` and child OpenSpec change govern product behavior;
  the parent shape continues to govern the surrounding harness. Product
  offerings are not shared-skill sources, tool facades, or installation
  surfaces. `projects/README.md` lists each immediate offering and links to its
  product entrypoint.

### Source-of-Truth Rules

- Shared workflow content belongs in `skills/` by default.
- Within `skills/`, `skills/personal/` is the primary locally authored workflow layer, while non-`personal/` trees remain either upstream-derived submodules, vendored copies, or intentional forks that must retain visible provenance.
- Tool skill directories such as `.claude/skills`, `.codex/skills`, `.gemini/skills`, and `.gemini/antigravity/skills` are mirrors or entrypoint surfaces, not the authored source of truth.
- Mirrored skill names are flattened by basename, so provenance must be reasoned about from the source tree rather than from the installed name alone.
- Tool namespaces may contain equivalents only when the target platform needs different metadata, formatting, or runtime semantics.
- A contributor introducing a second copy of shared logic must document which copy is authoritative, whether the content is locally authored or upstream-derived, and why the fork exists.

### Distribution Model

- The repository is designed to be cloned or vendored as a submodule into a local machine.
- Tool-specific roots are then symlinked or copied into home-directory config locations.
- Shared skills may be copied or symlinked into tool-specific skill directories, but their authored source remains under `skills/`.
- Explicit local opt-in may additionally link externally owned product
  capabilities. The HUD installer selects only `th-hud-publish` and
  `hud-projection` from a tze-hud main checkout, records that source in ignored
  `.tze-hud-repo`, and reuses the normal direct-link/shallow-wrapper generator.
  Manifests identify these entries as `external`; their manuals and adapter
  remain authoritative in tze-hud, with no copied workflow or credentials.
  This does not enable automatic discovery of external repositories or
  repository-navigation skills in global catalogs.
- In practice, local installation may pass through in-repo mirror surfaces such as `.claude/skills` or directly into home-directory skill paths; neither mirror layer supersedes the source tree.
- Repository-shape navigation is repo-scoped: the tool skill surfaces
  (`.claude/skills`, `.codex/skills`, `.gemini/skills`) double as the user's
  global skill catalogs on installed machines, so no repository-specific
  skills are mirrored into them. Sessions started inside this repository are
  routed to `about/` and `openspec/` by the project instruction files
  (`CLAUDE.md`, `AGENTS.md`), with `about/README.md` and the pillar READMEs
  as the navigation layer.
- Product-local OpenSpec commands run from the offering root. Root-level
  OpenSpec commands cover the `ai-bootstrap` repository-shape change and do
  not aggregate child product changes; `projects/README.md` must route readers
  to each product's own `about/README.md`.
- OpenCode currently installs as config under `$HOME/.config/opencode` rather than participating in the in-repo skill-mirror layout used by Claude, Codex, and Gemini.
- Regeneration or refresh flows must be explicit and scriptable. For example, `scripts/refresh.sh` is the supported way to rebuild the pinned browser bundles shared by the Excalidraw and viz workflows under `th-design`.

### Runtime and Local-Only State

- Secrets, caches, session traces, runtime IDs, and per-machine overrides are not canonical assets.
- When such data must live under a tool namespace for runtime reasons, it must be gitignored or otherwise excluded from the repository contract.
- Versioned baseline settings are allowed when they are portable, non-secret defaults rather than machine-private state.

### Documentation Contract

- Top-level README material explains repository purpose and installation.
- Doctrine explains placement rules and boundaries.
- Craft-and-care explains the execution-quality bar for changes to shared
  assets, adapters, documentation, and local-only boundaries.
- Topology explains where repository layers live and how they connect.
- OpenSpec records normative requirements so future audits can test whether the repo still matches its intended shape.
- Project instruction files (`CLAUDE.md`, `AGENTS.md`) route in-repo agents
  back to the canonical doctrine, topology, standards, and spec documents
  instead of redefining them.

### Governance and Lifecycle

- `Draft` means the contract is authored and reviewed, but still awaiting human ratification.
- `Accepted` means a human maintainer has reviewed the RFC, confirmed it matches the live repository, and decided it is the current contract of record.
- `Superseded` means a later RFC or explicit contract amendment replaces this one.
- Every status change must cite the review round(s) and rationale that justified it.
- Review rounds should record scope, findings, unresolved risks, and the next decision needed so later maintainers can audit what was and was not examined.

## Integration

RFC 0001 governs every top-level component:

- `skills/` is the primary cross-tool workflow layer and local mirroring source.
- `agents/` is a secondary reference corpus rather than the main execution path.
- `.claude/`, `.codex/`, `.gemini/`, and `opencode/` are adapter surfaces.
- `about/` and `openspec/` document and constrain the structure above.
- `projects/` contains independently shaped product offerings whose local
  `about/` and child OpenSpec changes govern product behavior without changing
  the parent harness's shared-skill, mirror, or installation contracts.
- Project instruction files route in-repo sessions into those canonical docs;
  no repository-specific skills live in the tool skill directories.

## Alternatives Considered

### Put Everything in Tool Namespaces

Rejected because it makes shared content hard to discover, duplicates logic across runtimes, and couples repository organization to current tool vendors.

### Keep Only Shared Content, No Tool Facades

Rejected because target platforms use different metadata formats and runtime conventions. Thin adapters are necessary even when canonical content is shared.

### Document Structure Only in README

Rejected because README prose is too easy to drift into marketing or setup guidance. Load-bearing structure needs doctrine, RFC, topology, and spec coverage.

## V1 Scope

V1 establishes repository-level contracts and an initial specification trail. It does not attempt to write RFCs for every individual skill or agent in the repository.
