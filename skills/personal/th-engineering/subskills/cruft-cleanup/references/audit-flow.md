# Cruft Cleanup Audit Flow

Use when applying this skill to a real refactor, rename, or migration.

## Scope

Map renamed interfaces and trace references through code, tests, flags,
configuration and environment keys. In a review, report remaining uses
and proposed migrations with file and line evidence. Leave edits to the
implementation owner.

## Review Checklist

Apply to paths confirmed retired under the [compatibility boundary](compat-boundary.md).
A test exercising supported older input stays until the obligation ends.

- [ ] No re-exports, aliases, or type aliases mapping old names to new names
- [ ] No old module paths that only re-export from the new location
- [ ] No feature flags or conditionals guarding fully migrated paths
- [ ] No wrapper functions whose only purpose is signature translation
- [ ] No tombstone comments such as `removed`, `deprecated`, `legacy`, or `TODO: delete after migration`
- [ ] No unused `_var` assignments kept "in case something imports them"
- [ ] No try/except or fallback blocks catching errors from removed code paths
- [ ] No default parameter values kept only to match an old interface
- [ ] No dead config keys, env vars, or CLI flags for removed modes
- [ ] All tests exercise the new interface directly
- [ ] Imports across the codebase use the new module or function names

## Authorized migration

Check for dynamically registered names, generated sources and persisted
values as well as static imports. Change the source of generated artifacts
and regenerate them. Exercise the new path at the caller. When a transition
is required, verify each supported intermediate state and rollback path.
Split only at a boundary that can be delivered safely on its own.
