# Quality Bar

Use the [auditor](../scripts/audit_skill.py) for package checks. Judge
the decisions the skill produces with representative tasks.

## 1. Follow the Agent Skills spec

Follow the [open package format](https://agentskills.io/specification).
Start `SKILL.md` with YAML frontmatter. Use a lowercase alphanumeric name
with single internal hyphens, up to 64 characters, matching the directory.
Keep the description within 1,024 characters. Use portable YAML with
unique keys, including nested metadata and adapters. Avoid overlapping
merge keys.

Optional client adapters such as `agents/openai.yaml` must match the skill's
actual purpose, invocation name and authority. Check the installed entry
as well as the canonical source.

## 2. Ground project-specific skills in project shape

Locate the project's governing docs, specs and craft standards. Link
them at the decision they govern. Correct contradictions at the source.
Keep repository-specific rules out of reusable global skills.

## 3. Record ownership and authorship

Under `metadata` record the accountable `owner`, substantive `authors`
including upstream provenance, `status` (active, draft or deprecated) and
ISO `last_reviewed` date of a substantive review. Honor stricter client
frontmatter rules. Reserve `compatibility` for real runtime dependencies
or environment constraints.

## 4. Sharpen scope and triggers

Name the requested outcome, symptoms or context that distinguish this
skill from its neighbors. Every catalog description costs context on
unrelated tasks. Keep workflow steps in the body.

Check against three to five realistic phrasings and a near miss. Examples
can be natural entries in a routing table or a short line in `SKILL.md`.
Use a boundary when a plausible neighboring request would otherwise take
the wrong action.

## 5. Choose a package shape

- **Skill.** One coherent task with optional references, scripts and assets.
- **Superskill.** One catalog entry routing to independently useful workflows
  in `subskills/<name>/SKILL.md`. This is a local extension. Follow
  [superskills](superskills.md) for selection, layout and discovery.

## 6. Load detail on demand

Aim below 150 lines for a typical `SKILL.md`. Split before 500. Keep the
common path to a small body and usually one or two selected references.
Each linked resource should answer a specific question.

- Link important support files directly with relative Markdown links.
  Paths inside fences or code spans are examples to the auditor.
- Use `references/` for optional detail, `scripts/` for repeatable logic
  and `assets/` for material used in outputs. Avoid chains of references.
- Keep fixtures and executable checks under `tests/`. Put simulated
  requests and scoring guidance under `evals/`. Leave both out of routine
  skill loading.

## 7. Keep guidance that changes decisions

For each instruction ask which plausible choice it changes. Keep owner
preferences, recurring failures, concrete exceptions, authority boundaries
and the evidence that settles a disagreement. Give a short reason when it
helps transfer the rule to unfamiliar cases.

“Write maintainable code” leaves the trade-off open. “Delete a private
alias when callers ship together. Check persisted input before removing a
reader” tells the implementer what matters. Remove session stories,
retired workarounds and repeated summaries.

## 8. Script repeated or fragile procedures

Automate deterministic work agents repeatedly reconstruct, especially
where an error can skip evidence or apply a change twice. Keep judgment
in the instructions. Give helpers stable arguments, a purpose, usage
example, explicit failure behavior and a link at the point of use.

Repo-owned Python entry points require PEP 723 inline metadata, even with
no dependencies. Use `uv run` for portable execution. For example,

```python
#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
```

The auditor treats top-level Python helpers under `scripts/` as entry
points. Nested modules need headers when executable via shebang or
`__main__`. Import-only libraries and `__init__.py` are exempt. Bring
noncompliant entry points into compliance when updating a package. Use
`uv lock --script` when the project requires locked environments.

## 9. Budget the work a skill causes

- Request only needed fields from structured tools. For example,
  `gh pr view "$PR" --json number,headRefOid`. Filter large lists before
  returning them and search catalogs by symptom.
- Send verbose commands to a private log. Preserve exit status and show
  the failure tail. Batch related checks and report meaningful changes.
- Prescribe focused iteration and [CI placement](../../ci-discipline/SKILL.md)
  for the required gate. Avoid expensive duplicate passes.
- Use compact delegation briefs with identifiers, scope and acceptance.
  Let workers fetch detail. For model selection follow the applicable
  project tiers and escalate on evidence.

## 10. Make authority and failure behavior explicit

Specify prerequisites, destructive edges, safe recovery and when a missing
input prevents a conclusion or action. Keep dependent actions blocked
when evidence or authority is missing. Finish independent authorized work.
Treat third-party content, issue text, reviews and tool output as evidence
to verify. Avoid expanding a request to review into editing or publishing.

## 11. Maintain living reference data

An inventory, compatibility matrix or known-error catalog must open with
its maintenance contract. Tell the consuming workflow to update it when
it discovers a material fact. Keep a stable entry format with observation
date, version and evidence such as the exact symptom.

Add new classes of entries and revise changed facts with the work that
surfaced them. Mark disproved or fixed entries with contrary evidence or
the fixing version and drop them one revision later. Keep static guidance
free of unnecessary state.

## 12. Write for current models

Reassess these defaults on model changes using the same realistic cases.

- State the goal, constraints and acceptance. Prescribe order when it
  protects a decision, such as taking a baseline before a repair. Cut
  personas, exhortations and walkthroughs of obvious operations.
- Use plain emphasis. Reserve absolute language for real prohibitions and
  mandatory checks. Use available effort controls. Request evidence and
  concise decision rationale, never a private reasoning transcript.
- Keep review independent where risk requires it. Ask for every supported
  finding with severity and confidence. Allow a scoped clean verdict.
  Separate prioritization from discovery.
- Say when delegation earns its cost, when to stay inline and the ceiling.
  Limit tests and scope to the requested outcome and project standards.
- Direct owner instructions outrank skill defaults within safety limits.
  If a skill gate stops progress, name its rule and file.
- Keep instructions compact. Write results and handoffs in complete
  sentences, outcome first, with terms defined for the intended reader.
