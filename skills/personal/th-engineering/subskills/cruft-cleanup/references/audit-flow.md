# Cruft Cleanup Audit Flow

Use when applying this skill to a real refactor, rename, or migration.

## Scope

Map renamed interfaces and trace references through code, tests, flags,
configuration and environment keys. In a review, report remaining uses
and proposed migrations with file and line evidence. Leave edits to the
implementation owner.

## Review Checklist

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

Verify compatibility obligations before removal. Update all same-repo
consumers and tests with the interface. Remove obsolete shims and flags.
Run targeted verification and search again for abandoned references. If a
change is too broad, split by component so each migration is complete.
