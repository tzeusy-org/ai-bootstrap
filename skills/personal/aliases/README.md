# Skill aliases

Three-letter, user-invocable shortcuts for the `th-*` superskills
(`/thp` → `th-projects`, and so on). Each is a thin `SKILL.md` that forwards to
its target, marked `disable-model-invocation: true` so the model's catalog
does not carry a second copy of the target's description.

| Alias | Target |
| --- | --- |
| `thd` | `th-design` |
| `the` | `th-engineering` |
| `thp` | `th-projects` |
| `tht` | `th-tooling` |
| `thw` | `th-writing` |

`th-workflow` has no alias: it is slated for decommission, and `thw` goes to
`th-writing`. When renaming or retiring a target superskill, update or delete
its alias here too.
