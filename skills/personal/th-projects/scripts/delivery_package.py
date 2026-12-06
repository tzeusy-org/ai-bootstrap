#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Cohesive delivery membership, guarded claims and recovery; never closes beads.

`plan` is read-only: it turns a `package:<name>` label into the manifest that
`claim` consumes, so nobody hand-writes membership.

A journal is written before each claim, outside tracked files. `recover` rolls
back only incomplete claim attempts, retaining pre-owned claims; `release`
relinquishes an active package explicitly and reopens unfinished work. Neither command deletes code or branches.
"""
from __future__ import annotations

import argparse
import fcntl
from contextlib import contextmanager
import json
import os
import re
import subprocess
import sys
from pathlib import Path
from typing import Any

SCHEMA = "beads-delivery/v1"
ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.-]*\Z")
HOLD_LABELS = {"no-dispatch", "needs-shaping", "owner-held", "human-gate", "held-for-owner", "scope:local-state"}
# A bead carrying one of these waits on an act only the human can take. `human`
# is the label `bd human` lists; the rest are this package's and trackers' gates.
OWNER_GATE_LABELS = frozenset({
    "human", "needs-human", "human-gate", "owner-held", "held-for-owner", "owner-session", "owner-run",
    "owner-signoff-pending", "physical-acceptance-pending", "live-acceptance-pending",
})
REVIEW_LABELS = frozenset({"pr-review", "pr-review-task", "review-correction"})
PACKAGE_LABEL = "package:"
PACKAGE_CAP_KEY = "beads.max_package_members"
DEFAULT_PACKAGE_CAP = 8


def delivery_branch(delivery: dict[str, Any]) -> str:
    """Return the accepted literal head; absence retains the strict anchor default."""
    return delivery.get("branch", f"agent/{delivery['anchor']}")


def validate_branch(branch: object, base_branch: str) -> None:
    """Validate a literal local branch name, never a ref expression or override.

    This is the branch-name subset of git-check-ref-format plus the package's
    protected-base and independent-review boundaries. No Git process is needed
    while validating tracker evidence.
    """
    if (
        not isinstance(branch, str)
        or not branch
        or branch in {"@", "HEAD", "main", "master", base_branch}
        or branch.startswith(("-", "refs/", "review/"))
        or ".." in branch
        or "@{" in branch
        or any(ord(char) <= 32 or ord(char) == 127 or char in "~^:?*[\\" for char in branch)
        or any(
            not part or part.startswith(".") or part.endswith((".", ".lock"))
            for part in branch.split("/")
        )
    ):
        raise ValueError("invalid-delivery-branch")


def validate_delivery(value: object) -> dict[str, Any]:
    if not isinstance(value, dict) or value.get("schema") != SCHEMA:
        raise ValueError("invalid-delivery-schema")
    for key in ("anchor", "owner", "outcome", "base_branch", "packet"):
        if not isinstance(value.get(key), str) or not value[key].strip():
            raise ValueError(f"invalid-delivery-{key}")
    members = value.get("members")
    if not isinstance(members, list) or not members or any(not isinstance(m, str) or not ID.fullmatch(m) for m in members):
        raise ValueError("invalid-delivery-members")
    if len(set(members)) != len(members) or value["anchor"] not in members:
        raise ValueError("duplicate-members-or-missing-anchor")
    if value.get("state", "active") not in {"active", "released"}:
        raise ValueError("invalid-delivery-state")
    validate_branch(delivery_branch(value), value["base_branch"])
    return value


def load_delivery(path: str | Path) -> dict[str, Any]:
    return validate_delivery(json.loads(Path(path).read_text(encoding="utf-8")))


def metadata(row: dict[str, Any]) -> dict[str, Any]:
    value = row.get("metadata") or {}
    if isinstance(value, str):
        value = json.loads(value)
    if not isinstance(value, dict):
        raise ValueError("invalid-bead-metadata")
    return value


def package_index(rows: list[dict[str, Any]]) -> dict[str, str]:
    """Validate visible package records and map member IDs to their anchor.

    Callers may supply only live rows: missing historical members are allowed,
    but every visible pointer must resolve to a visible, active anchor.
    """
    if not isinstance(rows, list) or any(not isinstance(row, dict) or not isinstance(row.get("id"), str) for row in rows):
        raise ValueError("invalid-delivery-records")
    by_id = {row["id"]: row for row in rows}
    if len(by_id) != len(rows):
        raise ValueError("duplicate-delivery-records")
    index: dict[str, str] = {}
    for row in rows:
        raw = metadata(row).get("delivery")
        if raw is None:
            continue
        delivery = validate_delivery(raw)
        if delivery["anchor"] != row["id"]:
            raise ValueError("delivery-anchor-mismatch")
        if delivery.get("state", "active") == "released":
            continue
        for member in delivery["members"]:
            if member in index and index[member] != row["id"]:
                raise ValueError("overlapping-delivery-membership")
            index[member] = row["id"]
            visible = by_id.get(member)
            if visible is not None:
                if member != row["id"] and str(visible.get("external_ref") or "").startswith("gh-pr:"):
                    raise ValueError("noncanonical-member-pr-reference")
                pointer = metadata(visible).get("delivery_anchor")
                if pointer != row["id"] and not (member == row["id"] and pointer is None):
                    raise ValueError("missing-or-conflicting-delivery-pointer")
                if visible.get("status") != "closed" and visible.get("assignee") != delivery["owner"]:
                    raise ValueError("delivery-owner-mismatch")
    for row in rows:
        pointer = metadata(row).get("delivery_anchor")
        if pointer is not None and index.get(row["id"]) != pointer:
            raise ValueError("unresolved-delivery-pointer")
    return index


def quarantined_package_index(rows: list[dict[str, Any]]) -> tuple[dict[str, str], dict[str, str]]:
    """`package_index`, except an inconsistent package is set aside, not fatal.

    One hand-released claim or stray pointer must not stop a whole tracker.
    Each manifest is validated alone with its visible members; a failing one,
    an overlapping pair and any dangling pointer are returned as
    `{bead id: reason}` for every bead they touch, and left out of the index.
    The caller admits none of those beads. What remains must still validate
    strictly, so an inconsistency this cannot attribute stays an error.
    """
    try:
        return package_index(rows), {}
    except ValueError:
        pass
    by_id = {row["id"]: row for row in rows}
    invalid: dict[str, str] = {}
    claimed: dict[str, str] = {}
    for row in rows:
        try:
            raw = metadata(row).get("delivery")
            pointer = metadata(row).get("delivery_anchor")
        except (ValueError, json.JSONDecodeError):
            invalid[row["id"]] = "invalid-bead-metadata"
            continue
        if pointer is not None and raw is None and pointer not in by_id:
            invalid[row["id"]] = "unresolved-delivery-pointer"
        if raw is None:
            continue
        members = [m for m in raw.get("members", []) if isinstance(m, str)] if isinstance(raw, dict) else []
        try:
            package_index([row, *(by_id[m] for m in members if m in by_id and m != row["id"])])
            reason = None
        except ValueError as exc:
            reason = str(exc)
        if isinstance(raw, dict) and raw.get("state") == "released":
            continue
        for member in members:
            if reason is None and member in claimed:
                reason = "overlapping-delivery-membership"
                for other in [m for m, anchor in claimed.items() if anchor == claimed[member]]:
                    invalid[other] = reason
        for member in {row["id"], *members}:
            if reason:
                invalid[member] = reason
            else:
                claimed[member] = row["id"]
    kept = []
    for row in rows:
        if row["id"] in invalid:
            row = {**row, "metadata": {k: v for k, v in (metadata(row) if invalid[row["id"]] != "invalid-bead-metadata" else {}).items()
                                       if k not in {"delivery", "delivery_anchor"}}}
        elif metadata(row).get("delivery_anchor") in invalid:
            invalid[row["id"]] = invalid[metadata(row)["delivery_anchor"]]
            row = {**row, "metadata": {k: v for k, v in metadata(row).items() if k != "delivery_anchor"}}
        kept.append(row)
    return package_index(kept), invalid


def package_cap(kv: object, override: int | None = None) -> int:
    """Member cap for one planned package: flag, else the kv key, else the default."""
    if override is not None and override >= 1:
        return override
    try:
        value = int(str(kv.get(PACKAGE_CAP_KEY) if isinstance(kv, dict) else None).strip())
    except (TypeError, ValueError):
        return DEFAULT_PACKAGE_CAP
    return value if value >= 1 else DEFAULT_PACKAGE_CAP


def plan_packages(rows: dict[str, dict[str, Any]], ready_ids: set[str], *, live_owners: set[str],
                  owner: str | None = None, cap: int = DEFAULT_PACKAGE_CAP,
                  only: set[str] | None = None) -> list[dict[str, Any]]:
    """Evaluate every `package:<name>` label as one planned delivery package.

    Pure and report-only; `references/delivery-model.md` ("Planned packages")
    is the rule this implements. `rows` holds the non-closed labelled beads plus
    whatever blocker rows the caller could read; an unread blocker is never
    assumed closed unless `bd ready` vouches for the member. `members` is what
    one dispatch may claim, anchor first; everything else is in `held` with its
    reason. Only a `ready` plan has members.
    """
    groups: dict[str, list[dict[str, Any]]] = {}
    names_of: dict[str, list[str]] = {}
    for row in rows.values():
        labels = [label for label in row.get("labels") or [] if isinstance(label, str)]
        names = sorted(label[len(PACKAGE_LABEL):] for label in labels if label.startswith(PACKAGE_LABEL) and label != PACKAGE_LABEL)
        if row.get("status") == "closed" or not names:
            continue
        names_of[row["id"]] = names
        for name in names:
            groups.setdefault(name, []).append(row)
    plans = []
    for name in sorted(groups):
        members = {row["id"]: row for row in groups[name]}
        plan: dict[str, Any] = {"package": name, "state": "ready", "reason": None, "anchor": None,
                                "anchor_source": None, "members": [], "held": [], "priority": None, "size": len(members)}
        plans.append(plan)
        order = lambda member: (members[member].get("priority") if type(members[member].get("priority")) is int else 4, member)

        def refuse(state: str, reason: str) -> None:
            plan.update(state=state, reason=reason)

        doubled = sorted(member for member in members if len(names_of[member]) > 1)
        declared, rollbacks, held, edges, foreign_live = [], set(), {}, {}, set()
        try:
            for member, row in members.items():
                planned = metadata(row).get("delivery_plan")
                planned = planned if isinstance(planned, dict) else {}
                if planned.get("anchor") is True:
                    declared.append(member)
                if isinstance(planned.get("rollback"), str) and planned["rollback"].strip():
                    rollbacks.add(planned["rollback"].strip())
                edges[member] = blocking_targets(member, row.get("dependencies"))
                labels = set(row.get("labels") or [])
                gate = sorted(labels & (HOLD_LABELS | OWNER_GATE_LABELS | REVIEW_LABELS))
                assignee = row.get("assignee") or ""
                pointer = metadata(row).get("delivery_anchor")
                if row.get("issue_type") == "epic":
                    held[member] = "epic"
                elif gate:
                    held[member] = "label:" + gate[0]
                elif assignee and assignee != owner:
                    held[member] = "claimed:" + assignee
                    if assignee in live_owners:
                        foreign_live.add(assignee)
                elif pointer is not None:
                    held[member] = f"in-delivery:{pointer}"
                elif row.get("status") not in {"open", "in_progress"}:
                    held[member] = f"status:{row.get('status')}"
                elif only is not None and member not in only:
                    held[member] = "not-selected"
        except ValueError:
            refuse("split-required", "invalid-member-record")
            continue
        if doubled:
            refuse("split-required", "member-in-several-packages:" + doubled[0])
        elif len(members) > cap:
            refuse("split-required", f"over-cap:{len(members)}>{cap}")
        elif len(rollbacks) > 1:
            refuse("split-required", "mixed-rollback:" + ",".join(sorted(rollbacks)))
        elif len(declared) > 1:
            refuse("split-required", "conflicting-declared-anchors")
        elif foreign_live:
            refuse("waiting", "foreign-live-claim:" + sorted(foreign_live)[0])

        def satisfied(member: str, target: str, runnable: set[str]) -> bool:
            if target in runnable:
                return True
            if target in rows:
                return rows[target].get("status") == "closed"
            return member in ready_ids

        runnable: set[str] = set()
        grew = True
        while grew:
            grew = False
            for member in members:
                if member not in held and member not in runnable and all(satisfied(member, t, runnable) for t in edges[member]):
                    runnable.add(member)
                    grew = True
        for member in sorted(members):
            if member not in held and member not in runnable:
                target = sorted(t for t in edges[member] if not satisfied(member, t, runnable))[0]
                held[member] = ("behind:" if target in members else "external-blocker:") + target
        plan["held"] = [{"id": member, "reason": held[member]} for member in sorted(held)]
        if plan["state"] != "ready":
            continue
        startable = sorted((m for m in runnable if not any(t in runnable for t in edges[m])), key=order)
        if not startable:
            refuse("waiting", "no-runnable-member")
            continue
        anchor = declared[0] if declared and declared[0] in startable else startable[0]
        plan.update(anchor=anchor, anchor_source="declared" if declared[:1] == [anchor] else "priority",
                    members=[anchor, *sorted(runnable - {anchor}, key=order)],
                    priority=min(order(member)[0] for member in runnable))
    return plans


def plan_delivery(client: "Beads", name: str, *, packet: str, base_branch: str, outcome: str | None,
                  cap: int | None, only: set[str] | None) -> dict[str, Any]:
    """Read-only: build the manifest one owner may claim for a planned package."""
    from datetime import datetime, timezone
    registry_scripts = Path(__file__).resolve().parents[1] / "subskills" / "beads-sprint" / "scripts"
    if str(registry_scripts) not in sys.path:
        sys.path.insert(0, str(registry_scripts))
    from sprint_registry import live_coordinator_ids

    listed = client.call("list", "--label", PACKAGE_LABEL + name, "--status=open,blocked,in_progress", "--json", "--limit", "0")
    ready = client.call("ready", "--json", "--brief", "--limit", "0", "--exclude-type", "epic")
    kv = client.call("kv", "list", "--json")
    if not isinstance(listed, list) or not isinstance(ready, list) or not isinstance(kv, dict):
        raise ValueError("invalid-tracker-response")
    rows = {row["id"]: row for row in listed if isinstance(row, dict) and isinstance(row.get("id"), str)}
    if not rows:
        raise ValueError("no-such-planned-package")
    ready_ids = {row["id"] for row in ready if isinstance(row, dict) and isinstance(row.get("id"), str)}
    for member in list(rows):
        if member not in ready_ids:
            for target in blocking_targets(member, rows[member].get("dependencies")):
                if target not in rows:
                    rows[target] = client.show(target)
    plan = plan_packages(rows, ready_ids, live_owners=live_coordinator_ids(kv, datetime.now(timezone.utc)),
                         owner=client.owner, cap=package_cap(kv, cap), only=only)
    plan = next(item for item in plan if item["package"] == name)
    if plan["state"] != "ready":
        raise ValueError(f"planned-package-{plan['state']}:{plan['reason']}")
    anchor = rows[plan["anchor"]]
    delivery = validate_delivery({"schema": SCHEMA, "anchor": plan["anchor"], "members": plan["members"],
                                  "owner": client.owner, "outcome": outcome or anchor.get("parent") or plan["anchor"],
                                  "base_branch": base_branch, "packet": packet})
    return {"delivery": delivery, "package": name, "anchor_source": plan["anchor_source"], "held": plan["held"]}


def validate_results(delivery: dict[str, Any], results: object) -> list[dict[str, str]]:
    if not isinstance(results, list):
        raise ValueError("member-results-must-be-array")
    found: set[str] = set()
    for result in results:
        if not isinstance(result, dict) or result.get("id") not in delivery["members"] or result["id"] in found:
            raise ValueError("invalid-or-duplicate-member-result")
        if result.get("status") not in {"satisfied", "partial", "blocked"}:
            raise ValueError("invalid-member-result-status")
        if not isinstance(result.get("evidence"), str) or not result["evidence"].strip():
            raise ValueError("missing-member-result-evidence")
        found.add(result["id"])
    if found != set(delivery["members"]):
        raise ValueError("member-results-do-not-cover-package")
    return results


def closure_plan(delivery: dict[str, Any], results: object, landed_main: bool) -> dict[str, Any]:
    """A recommendation only: merge is necessary, never sufficient for closure."""
    checked = validate_results(delivery, results)
    close = [r["id"] for r in checked if landed_main and r["status"] == "satisfied"]
    return {"close": close, "retain": [m for m in delivery["members"] if m not in close], "outcome": delivery["outcome"], "outcome_complete": False}


def content_verdict_reusable(record: dict[str, Any], inputs: dict[str, str]) -> bool:
    """Only content verdicts with complete, unchanged declared inputs qualify.

    The owner declares the relevant source/spec/tool/config inputs. Runtime
    observations never qualify through this content-only seam.
    """
    return bool(record.get("kind") == "content" and record.get("verdict") == "pass" and record.get("inputs") and record["inputs"] == inputs)


class Beads:
    def __init__(self, repo_root: str, owner: str):
        self.repo_root = str(Path(repo_root).resolve())
        self.owner = owner
        self.prefix = ["bd", "-C", self.repo_root, "--actor", owner]

    def call(self, *args: str) -> Any:
        result = subprocess.run([*self.prefix, *args], capture_output=True, text=True, timeout=30, check=False)
        if result.returncode:
            raise RuntimeError(f"bd-{args[0]}-failed:{result.returncode}")
        return json.loads(result.stdout) if result.stdout.strip() else None

    def show(self, member: str) -> dict[str, Any]:
        value = self.call("show", member, "--json")
        row = value[0] if isinstance(value, list) and len(value) == 1 else value
        if not isinstance(row, dict) or row.get("id") != member:
            raise ValueError("invalid-bead-response")
        return row


def save_journal(path: Path, value: dict[str, Any], *, initial: bool = False) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    temp = path if initial else path.with_suffix(path.suffix + ".tmp")
    with temp.open("x" if initial else "w", encoding="utf-8") as stream:
        json.dump(value, stream, separators=(",", ":"))
        stream.flush()
        os.fsync(stream.fileno())
    if not initial:
        os.replace(temp, path)
    directory_fd = os.open(path.parent, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory_fd)
    finally:
        os.close(directory_fd)


def blocking_targets(member: str, value: object) -> list[str]:
    """Accept nested bd-show and legacy edge rows, rejecting equivocal identity."""
    if value is None:
        return []
    if not isinstance(value, list):
        raise ValueError("invalid-dependency-collection")
    targets = []
    for dep in value:
        if not isinstance(dep, dict):
            raise ValueError("invalid-dependency-record")
        kinds = [dep[key] for key in ("dependency_type", "type") if key in dep]
        ids = [dep[key] for key in ("depends_on_id", "id") if key in dep]
        if (not kinds or any(not isinstance(kind, str) or not kind or kind.strip() != kind for kind in kinds)
            or len(set(kinds)) != 1 or not ids
            or any(not isinstance(target, str) or not ID.fullmatch(target) for target in ids)
            or len(set(ids)) != 1 or ("issue_id" in dep and dep["issue_id"] != member)):
            raise ValueError("invalid-or-contradictory-dependency")
        if kinds[0] == "blocks":
            targets.append(ids[0])
    return targets


def check_ready(delivery: dict[str, Any], rows: dict[str, dict[str, Any]], client: Beads) -> None:
    members = set(delivery["members"])
    edges: dict[str, list[str]] = {member: [] for member in members}
    for member, row in rows.items():
        if row.get("status") not in {"open", "in_progress"}:
            raise ValueError(f"member-not-runnable:{member}")
        if row.get("assignee") not in {None, "", delivery["owner"]}:
            raise ValueError(f"foreign-member-owner:{member}")
        if set(row.get("labels") or []) & HOLD_LABELS:
            raise ValueError(f"member-held:{member}")
        meta = metadata(row)
        if meta.get("delivery_anchor") not in {None, delivery["anchor"]}:
            raise ValueError(f"member-already-packaged:{member}")
        previous = meta.get("delivery")
        if previous is not None and previous != delivery:
            previous = validate_delivery(previous)
            if member != delivery["anchor"] or previous.get("state", "active") != "released":
                raise ValueError(f"conflicting-delivery:{member}")
        if member != delivery["anchor"] and str(row.get("external_ref") or "").startswith("gh-pr:"):
            raise ValueError(f"member-has-external-reference:{member}")
        edges[member] = []
        for target in blocking_targets(member, row.get("dependencies")):
            if target in members:
                edges[member].append(target)
            elif client.show(target).get("status") != "closed":
                raise ValueError(f"external-blocker:{member}:{target}")
    visiting: set[str] = set()
    done: set[str] = set()

    def walk(member: str) -> None:
        if member in visiting:
            raise ValueError("cyclic-package-dependencies")
        if member in done:
            return
        visiting.add(member)
        for target in edges[member]:
            walk(target)
        visiting.remove(member)
        done.add(member)
    for member in members:
        walk(member)


def validate_claim_history(journal: dict[str, Any], delivery: dict[str, Any]) -> None:
    """Retain the exact original acquisition set and supported recovery records."""
    if (journal.get("schema") != "beads-delivery-journal/v1"
        or journal.get("attempted") != delivery["members"]
        or not isinstance(journal.get("before"), dict) or set(journal["before"]) != set(delivery["members"])):
        raise ValueError("invalid-reconciliation-claim-history")
    if any(not isinstance(prior, dict) or set(prior) != {"status", "assignee", "metadata"}
           or prior.get("status") not in ("open", "in_progress", "blocked", "closed")
           or prior.get("assignee") not in (None, "", delivery["owner"])
           or not isinstance(prior.get("metadata"), dict) for prior in journal["before"].values()):
        raise ValueError("invalid-reconciliation-claim-history")


def validate_branch_reconciliation(journal: dict[str, Any]) -> dict[str, Any] | None:
    """Validate durable history, without asking whether its historical PR is open."""
    if "branch_reconciliation" not in journal:
        return None
    saved = journal["branch_reconciliation"]
    reason = "branch-reconciliation-incomplete-or-invalid-history"
    if (not isinstance(saved, dict) or set(saved) != {"schema", "from", "to", "binding", "phase"}
        or saved.get("schema") != "beads-branch-reconciliation/v1"
        or saved.get("phase") not in ("prepared", "tracker-written", "complete")):
        raise ValueError(reason)
    if journal.get("state") not in (("active", "release-incomplete", "released") if saved["phase"] == "complete" else ("active",)):
        raise ValueError(reason)
    old, target = validate_delivery(saved["from"]), validate_delivery(saved["to"])
    if ("branch" in old or "branch" not in target or target != {**old, "branch": target["branch"]}
        or target.get("state", "active") != "active"
        or journal.get("delivery") != (target if saved["phase"] == "complete" else old)):
        raise ValueError(reason)
    validate_claim_history(journal, old)
    binding = saved["binding"]
    if (not isinstance(binding, dict) or set(binding) != {"repo_root", "worktree", "common_dir",
                                                       "repository", "pr", "head", "branch", "base_branch"}
        or binding.get("repo_root") != journal.get("repo_root")
        or binding.get("branch") != target["branch"] or binding.get("base_branch") != target["base_branch"]
        or type(binding.get("pr")) is not int or binding["pr"] <= 0
        or not isinstance(binding.get("head"), str) or not re.fullmatch(r"[0-9a-f]{40}", binding["head"])
        or not isinstance(binding.get("repository"), str)
        or not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", binding["repository"])):
        raise ValueError(reason)
    for key in ("repo_root", "worktree", "common_dir"):
        value = binding[key]
        if not isinstance(value, str) or "\0" in value or not os.path.isabs(value) or os.path.normpath(value) != value:
            raise ValueError(reason)
    return saved


def release_claims(client: Beads, journal: dict[str, Any], path: Path, *, recovery: bool, rollback: bool = False) -> dict[str, Any]:
    delivery = validate_delivery(journal["delivery"])
    if journal.get("repo_root") != client.repo_root:
        raise ValueError("journal-repository-mismatch")
    if journal.get("state") == "released":
        return {"state": "released", "released": [], "failures": [], "work_preserved": True}
    if recovery and journal.get("state") not in {"claiming", "recovery-incomplete"}:
        raise ValueError("recover-requires-incomplete-claim-attempt-use-release-for-active-package")
    if not recovery and not rollback:
        reconciliation = validate_branch_reconciliation(journal)
        if reconciliation is not None and reconciliation["phase"] != "complete":
            raise ValueError("branch-reconciliation-incomplete-resume-first")
        current = metadata(client.show(delivery["anchor"])).get("delivery")
        if current not in (delivery, {**delivery, "state": "released"}):
            raise ValueError("journal-delivery-mismatch-reconcile-before-release")
    failed: list[str] = []
    released: list[str] = []
    foreign: list[dict[str, str]] = []
    for member in reversed(journal["attempted"]):
        prior = journal["before"][member]
        try:
            current = client.show(member)
            if current.get("assignee") != delivery["owner"]:
                if current.get("assignee") and current.get("assignee") != prior.get("assignee"):
                    foreign.append({"id": member, "assignee": current["assignee"]})
                    if not rollback:
                        failed.append(member)
                continue
            if metadata(current).get("delivery_anchor") not in {None, delivery["anchor"]}:
                raise ValueError("member-now-belongs-to-another-package")
            assignee = (prior.get("assignee") or "") if recovery else ""
            update = ["update", member, "--if-assignee", delivery["owner"], "--assignee", assignee, "--json"]
            if recovery:
                update += ["--status", prior["status"]]
            elif current.get("status") == "in_progress":
                update += ["--if-status", "in_progress", "--status", "open"]
            restore_metadata: dict[str, Any] = {}
            unset_metadata: list[str] = []
            for key in ("delivery_anchor", "delivery"):
                old = metadata(prior).get(key) if recovery else None
                if not recovery and member == delivery["anchor"] and key == "delivery":
                    old = {**delivery, "state": "released"}
                if old is None:
                    unset_metadata += ["--unset-metadata", key]
                else:
                    restore_metadata[key] = old
            # Native bd rejects combining typed --metadata with key deletions.
            # Keep the claim through both metadata operations; relinquish it last.
            metadata_update = ["update", member, "--if-assignee", delivery["owner"], "--json"]
            if unset_metadata:
                client.call(*metadata_update, *unset_metadata)
            if restore_metadata:
                client.call(*metadata_update, "--metadata", json.dumps(restore_metadata, separators=(",", ":")))
            client.call(*update)
            released.append(member)
        except (RuntimeError, ValueError, subprocess.TimeoutExpired):
            failed.append(member)
    journal["state"] = ("recovery-incomplete" if recovery else "release-incomplete") if failed else "released"
    journal["release_failures"] = failed
    journal["foreign_claims"] = foreign
    save_journal(path, journal)
    return {"state": journal["state"], "released": released, "failures": failed, "foreign_claims": foreign, "work_preserved": True}


def claim_delivery(client: Beads, delivery: dict[str, Any], path: Path) -> dict[str, Any]:
    if path.exists():
        raise ValueError("journal-already-exists-use-recover-or-a-new-journal")
    rows = {member: client.show(member) for member in delivery["members"]}
    check_ready(delivery, rows, client)
    journal = {"schema": "beads-delivery-journal/v1", "repo_root": client.repo_root, "delivery": delivery, "before": {m: {"status": row["status"], "assignee": row.get("assignee"), "metadata": {k: v for k, v in metadata(row).items() if k in {"delivery", "delivery_anchor"}}} for m, row in rows.items()}, "attempted": [], "state": "claiming"}
    save_journal(path, journal, initial=True)
    try:
        for member in delivery["members"]:
            journal["attempted"].append(member)
            save_journal(path, journal)
            client.call("update", member, "--claim", "--json")
            # Recheck status and blockers after the atomic ownership operation.
            check_ready(delivery, {member: client.show(member)}, client)
        for member in delivery["members"]:
            package_metadata: dict[str, Any] = {"delivery_anchor": delivery["anchor"]}
            if member == delivery["anchor"]:
                package_metadata["delivery"] = delivery
            client.call("update", member, "--if-assignee", delivery["owner"], "--metadata", json.dumps(package_metadata, separators=(",", ":")), "--json")
        package_index([client.show(member) for member in delivery["members"]])
    except (RuntimeError, ValueError, subprocess.TimeoutExpired):
        release_claims(client, journal, path, recovery=True, rollback=True)
        raise
    journal["state"] = "active"
    save_journal(path, journal)
    return {"state": "active", "anchor": delivery["anchor"], "members": delivery["members"], "branch": delivery_branch(delivery)}



@contextmanager
def journal_lock(path: Path):
    """Serialize journal consumers; coordinator repository custody is also required."""
    with path.with_suffix(path.suffix + ".lock").open("a") as stream:
        fcntl.flock(stream, fcntl.LOCK_EX | fcntl.LOCK_NB)
        yield


def inspect_branch_binding(repo_root: str, worktree: str, delivery: dict[str, Any], pr: int, head: str) -> dict[str, Any]:
    """Read actual Git and current same-repository PR identity; never trust a receipt."""
    if type(pr) is not int or pr <= 0 or (not isinstance(head, str) or not re.fullmatch(r"[0-9a-f]{40}", head)):
        raise ValueError("invalid-reconciliation-pr-or-head")
    root, source = Path(repo_root).resolve(), Path(worktree).resolve()

    def read(argv: list[str], cwd: Path) -> str:
        environment = {key: value for key, value in os.environ.items() if not key.startswith("GIT_")}
        environment.update(GIT_CONFIG_NOSYSTEM="1", GIT_CONFIG_GLOBAL="/dev/null")
        result = subprocess.run(argv, cwd=cwd, env=environment, capture_output=True, text=True, timeout=30, check=False)
        if result.returncode:
            raise RuntimeError("reconciliation-binding-read-failed")
        return result.stdout.strip()

    if read(["git", "rev-parse", "--show-toplevel"], root) != str(root):
        raise ValueError("reconciliation-repository-root-mismatch")
    if read(["git", "rev-parse", "--show-toplevel"], source) != str(source):
        raise ValueError("reconciliation-worktree-root-mismatch")
    common = read(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], root)
    if common != read(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"], source):
        raise ValueError("reconciliation-foreign-worktree")
    if read(["git", "symbolic-ref", "--short", "HEAD"], source) != delivery_branch(delivery):
        raise ValueError("reconciliation-branch-mismatch")
    if read(["git", "rev-parse", "HEAD"], source) != head:
        raise ValueError("reconciliation-head-mismatch")
    if read(["git", "status", "--porcelain=v1", "--untracked-files=no"], source):
        raise ValueError("reconciliation-tracked-source-dirty")
    repo = read(["gh", "repo", "view", "--json", "nameWithOwner", "--jq", ".nameWithOwner"], root)
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", repo):
        raise ValueError("invalid-reconciliation-repository")
    data = json.loads(read(["gh", "pr", "view", str(pr), "--repo", repo, "--json",
        "number,state,headRefName,headRefOid,baseRefName,isCrossRepository,headRepository,headRepositoryOwner"], root))
    if not isinstance(data, dict) or type(data.get("number")) is not int or data["number"] != pr:
        raise ValueError("reconciliation-pr-mismatch")
    if (data.get("state") != "OPEN" or data.get("isCrossRepository") is not False
        or data.get("headRefName") != delivery_branch(delivery) or data.get("headRefOid") != head
        or data.get("baseRefName") != delivery["base_branch"]
        or not isinstance(data.get("headRepository"), dict)
        or data["headRepository"].get("name") != repo.split("/")[1]
        or not isinstance(data.get("headRepositoryOwner"), dict)
        or data["headRepositoryOwner"].get("login") != repo.split("/")[0]):
        raise ValueError("reconciliation-pr-binding-mismatch")
    return {"repo_root": str(root), "worktree": str(source), "common_dir": common,
            "repository": repo, "pr": pr, "head": head, "branch": delivery_branch(delivery),
            "base_branch": delivery["base_branch"]}


def reconcile_branch(client: Beads, journal: dict[str, Any], path: Path,
                     target: dict[str, Any], *, worktree: str, pr: int, head: str) -> dict[str, Any]:
    """One-time branch-only amendment of an ACTIVE package, with durable resume.

    Caller holds repository custody and journal_lock. No claim/release, status,
    member pointer, arbitrary identity amendment or caller-supplied binding proof.
    """
    target = validate_delivery(target)
    if (journal.get("schema") != "beads-delivery-journal/v1" or journal.get("state") != "active"
        or journal.get("repo_root") != client.repo_root):
        raise ValueError("reconciliation-requires-exact-active-journal")
    current_delivery = validate_delivery(journal["delivery"])
    saved = validate_branch_reconciliation(journal)
    old = saved["from"] if saved is not None else current_delivery
    if ("branch" in old or "branch" not in target or target != {**old, "branch": target["branch"]}
        or target.get("state", "active") != "active" or client.owner != old["owner"]):
        raise ValueError("reconciliation-identity-change-forbidden")
    validate_claim_history(journal, old)
    binding = inspect_branch_binding(client.repo_root, worktree, target, pr, head)
    if saved is not None and (saved["to"] != target or saved["binding"] != binding):
        raise ValueError("conflicting-branch-reconciliation")

    def rows_for(allowed: tuple[dict[str, Any], ...]) -> dict[str, dict[str, Any]]:
        rows = {member: client.show(member) for member in old["members"]}
        for member, row in rows.items():
            if (row.get("assignee") != old["owner"] or row.get("status") not in {"in_progress", "blocked", "closed"}
                or set(row.get("labels") or []) & HOLD_LABELS):
                raise ValueError("reconciliation-member-owner-state-or-hold-mismatch")
        anchor = rows[old["anchor"]]
        if (metadata(anchor).get("delivery") not in allowed
            or anchor.get("external_ref") != f"gh-pr:{pr}"):
            raise ValueError("reconciliation-anchor-delivery-or-pr-mismatch")
        package_index(list(rows.values()))
        return rows

    allowed = (old,) if saved is None else (old, target) if saved["phase"] == "prepared" else (target,)
    rows = rows_for(allowed)
    if saved is None:
        saved = {"schema": "beads-branch-reconciliation/v1", "from": old, "to": target,
                 "binding": binding, "phase": "prepared"}
        journal["branch_reconciliation"] = saved
        save_journal(path, journal)
    if saved["phase"] == "complete":
        return {"state": "active", "branch": target["branch"], "reconciliation": "complete", "resumed": True}
    # Re-read all claims and the current provider/Git binding after durable intent.
    rows = rows_for((old, target) if saved["phase"] == "prepared" else (target,))
    if inspect_branch_binding(client.repo_root, worktree, target, pr, head) != binding:
        raise ValueError("reconciliation-binding-changed")
    anchor = rows[old["anchor"]]
    if metadata(anchor)["delivery"] == old:
        client.call("update", old["anchor"], "--if-assignee", old["owner"],
                    "--if-status", anchor["status"], "--metadata", json.dumps({"delivery": target}, separators=(",", ":")), "--json")
    rows_for((target,))
    saved["phase"] = "tracker-written"
    save_journal(path, journal)
    if inspect_branch_binding(client.repo_root, worktree, target, pr, head) != binding:
        raise ValueError("reconciliation-binding-changed")
    rows_for((target,))
    journal["delivery"] = target
    saved["phase"] = "complete"
    save_journal(path, journal)
    return {"state": "active", "branch": target["branch"], "reconciliation": "complete", "resumed": False}


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("validate", "plan", "claim", "recover", "release", "reconcile-branch", "closure-plan"))
    parser.add_argument("--package", help="plan: the planned package name, as in its package:<name> label.")
    parser.add_argument("--owner", help="plan: the lifecycle actor that will claim the manifest.")
    parser.add_argument("--packet", help="plan: locator of the current operative packet.")
    parser.add_argument("--base-branch", default="main")
    parser.add_argument("--outcome", help="plan: accepted outcome id; default the anchor's parent, else the anchor.")
    parser.add_argument("--max-members", type=int, help="plan: member cap; default the beads.max_package_members kv key, else 8.")
    parser.add_argument("--only", help="plan: comma-separated members this dispatch may take.")
    parser.add_argument("--out", type=Path, help="plan: where to write the manifest; refuses to overwrite.")
    parser.add_argument("--delivery-file", type=Path)
    parser.add_argument("--repo-root")
    parser.add_argument("--journal", type=Path)
    parser.add_argument("--results-file", type=Path)
    parser.add_argument("--worktree")
    parser.add_argument("--pr-number", type=int)
    parser.add_argument("--expected-head")
    parser.add_argument("--landed-main", action="store_true", help="Use only after independently confirming landing on main; never inferred from an integration branch merge.")
    args = parser.parse_args()
    try:
        if args.command in {"recover", "release", "reconcile-branch"}:
            if not args.repo_root or not args.journal:
                raise ValueError("repo-root-and-journal-required")
            with journal_lock(args.journal):
                journal = json.loads(args.journal.read_text(encoding="utf-8"))
                delivery = validate_delivery(journal["delivery"])
                client = Beads(args.repo_root, delivery["owner"])
                if args.command == "reconcile-branch":
                    if not args.delivery_file or not args.worktree or not args.pr_number or not args.expected_head:
                        raise ValueError("reconciliation-delivery-worktree-pr-head-required")
                    result = reconcile_branch(client, journal, args.journal, load_delivery(args.delivery_file),
                                              worktree=args.worktree, pr=args.pr_number, head=args.expected_head)
                else:
                    result = release_claims(client, journal, args.journal, recovery=args.command == "recover")
        elif args.command == "plan":
            if not (args.repo_root and args.package and args.owner and args.packet and args.out):
                raise ValueError("repo-root-package-owner-packet-and-out-required")
            result = plan_delivery(Beads(args.repo_root, args.owner), args.package, packet=args.packet,
                                   base_branch=args.base_branch, outcome=args.outcome, cap=args.max_members,
                                   only=set(args.only.split(",")) if args.only else None)
            with args.out.open("x", encoding="utf-8") as stream:
                json.dump(result["delivery"], stream, separators=(",", ":"))
        else:
            if not args.delivery_file:
                raise ValueError("delivery-file-required")
            delivery = load_delivery(args.delivery_file)
            if args.command == "validate":
                result = delivery
            elif args.command == "closure-plan":
                if not args.results_file:
                    raise ValueError("results-file-required")
                result = closure_plan(delivery, json.loads(args.results_file.read_text(encoding="utf-8")), args.landed_main)
            else:
                if not args.repo_root or not args.journal:
                    raise ValueError("repo-root-and-journal-required")
                result = claim_delivery(Beads(args.repo_root, delivery["owner"]), delivery, args.journal)
        print(json.dumps(result, separators=(",", ":")))
        return 1 if result.get("failures") else 0
    except (OSError, ValueError, RuntimeError, KeyError, subprocess.TimeoutExpired) as exc:
        print(json.dumps({"status": "blocked", "reason": str(exc)}, separators=(",", ":")))
        return 1


if __name__ == "__main__":
    sys.exit(main())
