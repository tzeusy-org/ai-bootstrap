---
name: config-surface-audit
description: >
  Use for “audit MCP servers”, “are permissions stale?” or “what hooks are configured?” when comparing tool settings with observable usage.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Requires uv (Python 3.11+) and explicitly approved config and transcript sources.
---

# Config Surface Audit

Run [config_usage.py](scripts/config_usage.py) once per approved source.
Use a reviewed Claude settings JSON or Codex config TOML and a dedicated
transcript root. Exclude credentials, ignored overrides and linked inputs.
Pass paths as arguments. Never print the raw files.

```bash
uv run "$PKG/scripts/config_usage.py" claude "$SETTINGS" "$CLAUDE_EVENTS" --as-of "$AS_OF_UTC" --days 90
uv run "$PKG/scripts/config_usage.py" codex "$CONFIG" "$CODEX_EVENTS" --as-of "$AS_OF_UTC" --days 90
```

PKG is this workflow’s directory. Each report shows only top-level server
names and counts, hook event names, allowlist length and coverage. It uses
the [usage audit](../audit-skill-hygiene/SKILL.md) reader for bounded,
timestamped Claude assistant tool calls or Codex response-item function
calls named `mcp__SERVER__TOOL`. Avoid double counting across config layers.

Report unknown coverage for missing inputs, parse failures, unsupported
schemas, omitted layers or unobserved dates. A zero alone cannot establish
disuse. Check approved workflow references and seasonal needs before
proposing removal. Hook execution and permission matches need separate
sanitized evidence. Never infer them from tool names.

Present a redacted change preview using key names and counts alone. Keep
values, command strings and URLs hidden. Obtain approval before editing and
verify the affected workflow after a change.
