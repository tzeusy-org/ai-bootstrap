#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Count registered MCP calls from one source using an explicit config and transcript root."""

import argparse
from datetime import timedelta
import json
from pathlib import Path
import re
import sys
import tomllib

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "audit-skill-hygiene" / "scripts"))
from skill_usage_audit import Observation, open_regular_input, parse_utc_timestamp, scan_claude, scan_codex, scan_source


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", choices=("claude", "codex"))
    parser.add_argument("config", type=Path)
    parser.add_argument("transcripts", type=Path)
    parser.add_argument("--as-of", type=parse_utc_timestamp, required=True)
    parser.add_argument("--days", type=int, default=90)
    args = parser.parse_args()
    claude = args.source == "claude"
    try:
        transcripts = args.transcripts.absolute()
        if args.days <= 0 or transcripts.resolve() != transcripts:
            raise ValueError
        start = args.as_of - timedelta(days=args.days)
        with open_regular_input(args.config) as stream:
            text = stream.read().decode("utf-8")
        config = json.loads(text) if claude else tomllib.loads(text)
        if not isinstance(config, dict):
            raise ValueError
        servers = config.get("mcpServers" if claude else "mcp_servers", {})
        hooks = config.get("hooks", {})
        permissions = config.get("permissions", {})
        if not all(isinstance(table, dict) for table in (servers, hooks, permissions)):
            raise ValueError
        allow = permissions.get("allow", [])
        if not isinstance(allow, list) or any(not isinstance(server, dict) for server in servers.values()):
            raise ValueError
        if any(not re.fullmatch(r"[A-Za-z0-9_.-]+", name) or "__" in name for name in (*servers, *hooks)):
            raise ValueError
    except (OverflowError, OSError, ValueError, RuntimeError):
        parser.error("invalid window or unavailable/unsupported config, coverage unknown")
    observation = Observation({name.encode(): name for name in servers}, start, start, args.as_of, mcp=True)
    scan, coverage = scan_source(args.transcripts, observation, scan_claude if claude else scan_codex)
    print(json.dumps({
        "source": args.source, "as_of": args.as_of.isoformat(), "days": args.days,
        "mcp_calls": {name: scan[name] for name in servers},
        "hook_events": sorted(hooks), "allow_count": len(allow),
        "coverage": coverage,
    }, sort_keys=True))


if __name__ == "__main__":
    main()
