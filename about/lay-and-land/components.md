# Components

## System Overview

```mermaid
flowchart TD
    R[ai-bootstrap repo]
    R --> TF[Tool facades]
    R --> SH[Shared authoring]
    R --> SU[Support utilities]
    R --> PO[Independent offerings]
    TF --> C[.claude]
    TF --> X[.codex]
    TF --> G[.gemini]
    TF --> O[opencode]
    SH --> A[agents/]
    SH --> S[skills/]
    SH --> D[about/ + openspec/]
    SU --> SC[scripts/]
    PO --> P[projects/]
```

## Component Inventory

| Component | Responsibility | Stability |
|-----------|----------------|-----------|
| `.claude/` | Tracked Claude config plus ignored runtime/plugin state; install target is `~/.claude` | Mixed tracked config + local runtime state |
| `.codex/` | Tracked Codex config; mirrored skills and most runtime state are ignored locally | Mixed tracked config + local runtime state |
| `.gemini/` | Tracked Gemini CLI config and agy hooks (`config/hooks.json`); mirrored skills, agy/antigravity runtime state, generated agy MCP config, and local auth/runtime data are ignored locally | Mixed tracked config + local runtime state |
| `opencode/` | OpenCode-specific config surface installed under `$HOME/.config/opencode`; no in-repo skill mirror surface today | Smaller tracked adapter |
| `skills/personal/` | Primary locally authored workflow layer, including Beads and project-shape methods | Canonical local authored layer |
| `skills/` non-`personal/` | Upstream-derived submodules, vendored skills, and intentional forks that still mirror from this repo locally | Canonical local mirror source with upstream provenance |
| `agents/` | Older tool-agnostic role prompts retained for reference or selective reuse | Secondary reference layer |
| `scripts/` | Repository-level maintenance utilities | Narrow support layer |
| `about/` | Human-and-agent orientation docs | New canonical documentation layer |
| `openspec/` | Normative requirements and change records | New canonical requirements layer |
| `projects/` | Independently shaped product offerings with product-local `about/` and OpenSpec authority | Separate from shared skill mirroring and installation flow |

## Boundary Notes

- `skills/` owns the main reusable workflow semantics and is the only layer mirrored broadly across tool skill directories.
- `skills/personal/` is the main locally maintained workflow surface; most other top-level skill trees retain upstream provenance.
- `agents/` is a reference layer, not the default execution path.
- Tool facades mix tracked baseline config with ignored runtime or mirror surfaces; they are not uniformly canonical.
- `about/` and `openspec/` own the explanation of where things belong and why.
- `projects/` makes product offerings discoverable without turning them into a
  root pillar, shared skill, tool facade, or installation dependency.
- Generated or vendored outputs may sit under a skill or tool facade, but only with a documented regeneration path.
- `th-projects/subskills/progress-dashboard/` owns reusable progress files, UI
  assets, incremental usage adapters and a per-session local server. Runtime
  snapshots/feedback stay under `~/.tmp/<slug>/`; the server is a disposable view
  of an owning workflow, not a shared service or control plane. Beads loopers and
  other workflows call its helper instead of embedding dashboard infrastructure.
- An explicit `scripts/install-tze-hud.sh` installation additionally exposes
  two externally owned HUD capabilities from the selected tze-hud main
  checkout. They are direct links/shallow wrappers, not authored or vendored
  ai-bootstrap skills. Ignored `.tze-hud-repo` selects their source; catalog
  manifests report `external` ownership. The product retains its manuals,
  adapter, pairing and runtime authority. See the root README for installation.
