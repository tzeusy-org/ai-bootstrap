---
name: dotfiles-review
description: >
  Use for “review my dotfiles”, “clean up my zshrc” or “are aliases conflicting?” to find duplicate names, dead references and startup risks.
metadata:
  owner: tze
  authors:
    - tze
    - Claude Fable 5
    - OpenAI Codex
  status: active
  last_reviewed: "2026-12-12"
compatibility: Requires Git and uv (Python 3.11+) in a dotfiles checkout.
---

# Dotfiles Review

1. From the repository root, list names with `git ls-files -- home_rcs to_source .config bootstrap.sh`.
   Select explicit known public startup or configuration files only. Exclude
   passwords, machine_specific, credentials, keys, token files, links,
   ignored files and any ambiguous entry before opening anything. Avoid
   recursive content searches and shell expansion of paths.
2. Run [definitions.py](scripts/definitions.py) with that exact list,
   for example `uv run "$PKG/scripts/definitions.py" home_rcs/.zshrc to_source/aliases`
   where PKG is this workflow’s directory. It checks the entire list before
   reading and groups common alias, function and export definitions by name.
   Stop on probe failures. The sensitive-line heuristic cannot certify safety.
   For any possible secret report only path and line, never the value or diff.
3. Confirm load order, intentional overrides, shadowing and availability of
   referenced binaries via static checks on allowed inputs. Conditional,
   generated and multiline definitions need separate review. Avoid sourcing
   files or launching an interactive shell. Keep excluded references opaque.
4. Separate confirmed conflicts from suggestions such as lazy loading or
   retiring dead plugins. Give file and line, rationale and a minimal safe
   change. After authorized edits repeat the scanner and use syntax-only
   checks with startup disabled on approved files. Report untested runtime
   behavior.
