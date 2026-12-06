#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Sprint lifecycle: one claimed epic per sprint, released cleanly; a session chains sprints.

    uv run scripts/sprint.py start   --repo-root "$REPO_ROOT" --runtime claude [--epic ID]
    uv run scripts/sprint.py start   --repo-root "$REPO_ROOT" --id "$SPRINT_ID"   # resume
    uv run scripts/sprint.py status  --repo-root "$REPO_ROOT" --id "$SPRINT_ID"
    uv run scripts/sprint.py cleanup --repo-root "$REPO_ROOT" --id "$SPRINT_ID"
    uv run scripts/sprint.py finish  --repo-root "$REPO_ROOT" --id "$SPRINT_ID"

`start` registers the session, then claims the best epic nobody live holds. The
claim is a compare-and-swap on the epic's assignee, so sessions started in the
same minute each win a different epic: a loser moves to the next one in rank
order. The epic stays `open`; only its assignee marks the sprint. An epic whose
holder has no live registration is adopted the same way. With no epic left the
sprint is `loose` and works standalone beads. `--id` resumes: the epic that id
already holds is returned and nothing new is claimed.

`status` is the handover. It rebuilds what a fresh session needs from the
tracker, git and the sprint's journals: the epic, every bead this id holds
with its PR, each worktree with whether it is dirty or unpublished, and each
package journal. Nothing is written, so it cannot go stale.

`cleanup` removes an implementation worktree and its local branch only when
all of this is proved: its branch's PR is merged, the worktree has no change
or untracked file, its HEAD is that PR's head, and no live peer holds the
bead. Anything else is kept and listed with the reason.

`finish` releases what the sprint holds: active packages through their
journals (`delivery_package.py` release), remaining beads by guarded update
(`in_progress` returns to `open`; `blocked` and `open` keep their status), then
the epic, and it deregisters. A package whose journal it cannot find is left
claimed and reported: clearing its members by hand would leave a manifest no
one owns. Stop or park subworkers first; `finish` does not.

Every command prints one JSON object. Exit 0 on success, 1 when something was
retained or a tracker call failed, 3 when `start` found the id already live.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

SCRIPTS = Path(__file__).resolve().parent
PACKAGE_SCRIPTS = SCRIPTS.parents[2] / "scripts"
for entry in (SCRIPTS, PACKAGE_SCRIPTS):
    if str(entry) not in sys.path:
        sys.path.insert(0, str(entry))

import delivery_package  # noqa: E402
import rank_ready_work as ranking  # noqa: E402
from sprint_registry import live_coordinator_ids, new_id  # noqa: E402

WORKTREES = Path(".worktrees") / "parallel-agents"
STATE = Path(".worktrees") / "sprints"
LIVE_STATUSES = "open,blocked,in_progress"


class Tracker:
    """Every tracker, registry and GitHub call a sprint makes; tests replace it."""

    def __init__(self, repo_root: Path, actor: str):
        self.repo_root, self.actor = repo_root, actor

    def bd(self, *args: str) -> tuple[int, Any]:
        result = subprocess.run(["bd", "-C", str(self.repo_root), "--actor", self.actor, *args],
                                capture_output=True, text=True, check=False)
        try:
            return result.returncode, json.loads(result.stdout) if result.stdout.strip() else None
        except json.JSONDecodeError:
            return result.returncode or 1, None

    def registry(self, command: str, *extra: str) -> int:
        return subprocess.run([sys.executable, str(SCRIPTS / "sprint_registry.py"), command, "--repo-root",
                               str(self.repo_root), "--id", self.actor, *extra], capture_output=True, check=False).returncode

    def snapshot(self) -> tuple[dict[str, Any] | None, dict[str, str] | None]:
        return ranking.collect(self.repo_root)

    def merged_head(self, branch: str) -> str | None:
        """Head commit of this branch's merged PR, or None when none is proved merged."""
        result = subprocess.run(["gh", "pr", "list", "--head", branch, "--state", "merged", "--limit", "1",
                                 "--json", "headRefOid", "--jq", ".[0].headRefOid // empty"],
                                cwd=self.repo_root, capture_output=True, text=True, check=False)
        return result.stdout.strip() or None if result.returncode == 0 else None


def git(cwd: Path, *args: str) -> tuple[int, str]:
    result = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True, check=False)
    return result.returncode, result.stdout.strip()


def state_dir(repo_root: Path, sprint_id: str) -> Path:
    return repo_root / STATE / sprint_id.replace(":", "-")


def held(tracker: Tracker) -> list[dict[str, Any]] | None:
    code, rows = tracker.bd("list", "--assignee", tracker.actor, f"--status={LIVE_STATUSES}", "--json", "--limit", "0")
    return rows if code == 0 and isinstance(rows, list) else None


def take(tracker: Tracker, bead: str, holder: str) -> bool:
    """Compare-and-swap the assignee; False when a peer changed it first."""
    return tracker.bd("update", bead, "--if-assignee", holder, "--assignee", tracker.actor, "--json")[0] == 0


def start(tracker: Tracker, *, resume: bool, epic: str | None, now: datetime) -> tuple[dict[str, Any], int]:
    code = tracker.registry("register", "--wake-minutes", "30", *([] if resume else ["--startup"]))
    if code:
        return {"error": "id-already-live" if code == 3 else "register-failed", "sprint_id": tracker.actor}, code
    snapshot, error = tracker.snapshot()
    if error:
        return {"error": error["code"], "scope": error["scope"], "sprint_id": tracker.actor}, 1
    report = {"sprint_id": tracker.actor, "epic": None, "adopted_from": None, "resumed": False, "loose": False,
              "budget": ranking.SPRINT_BUDGET, "state_dir": str(state_dir(tracker.repo_root, tracker.actor))}
    epics = {row["id"]: row for row in snapshot["live"] if row.get("issue_type") == "epic"}
    mine = sorted(eid for eid, row in epics.items() if row.get("assignee") == tracker.actor)
    if mine:
        report.update(epic=mine[0], resumed=True)
    else:
        offered = ranking.rank(snapshot, now=now, coordinator=tracker.actor)["sprint_epics"]
        live = live_coordinator_ids(snapshot["kv"], now)
        if epic:
            # A named epic may have no ready bead yet; it is still claimable when free or its holder is dead.
            holder = ranking.text(epics.get(epic, {}).get("assignee"))
            offered = [] if epic not in epics or holder in live else [{"id": epic, "holder": holder or None}]
        for entry in offered:
            if take(tracker, entry["id"], entry["holder"] or ""):
                report.update(epic=entry["id"], adopted_from=entry["holder"])
                break
        else:
            report["loose"] = True
    Path(report["state_dir"]).mkdir(parents=True, exist_ok=True)
    return report, 0


def worktrees(repo_root: Path) -> list[dict[str, str]]:
    code, listing = git(repo_root, "worktree", "list", "--porcelain")
    found, entry = [], {}
    for line in listing.splitlines() + [""] if code == 0 else []:
        if not line and entry:
            path = Path(entry.get("worktree", ""))
            if path.parent == (repo_root / WORKTREES).resolve() and entry.get("branch", "").startswith("refs/heads/"):
                found.append({"bead": path.name, "path": str(path), "branch": entry["branch"][len("refs/heads/"):],
                              "head": entry.get("HEAD", "")})
            entry = {}
        elif line:
            key, _, value = line.partition(" ")
            entry[key] = value
    return found


def cleanup(tracker: Tracker, *, now: datetime) -> dict[str, list[dict[str, str]]]:
    code, kv = tracker.bd("kv", "list", "--json")
    live = live_coordinator_ids(kv, now) if code == 0 and isinstance(kv, dict) else None
    removed, kept = [], []
    for tree in worktrees(tracker.repo_root):
        path = Path(tree["path"])
        code, shown = tracker.bd("show", tree["bead"], "--json")
        row = shown[0] if code == 0 and isinstance(shown, list) and len(shown) == 1 else None
        holder = ranking.text(row.get("assignee")) if isinstance(row, dict) else None
        merged = tracker.merged_head(tree["branch"])
        dirty = git(path, "status", "--porcelain")
        reason = ("tracker-unreadable" if live is None or row is None
                  else "held-by-live-peer" if holder != tracker.actor and holder in live
                  else "pr-not-merged" if merged is None
                  else "uncommitted-or-untracked-files" if dirty[0] != 0 or dirty[1]
                  else "head-differs-from-merged-pr" if tree["head"] != merged
                  else None)
        if reason is None and git(tracker.repo_root, "worktree", "remove", str(path))[0] != 0:
            reason = "worktree-remove-refused"
        if reason:
            kept.append({"bead": tree["bead"], "reason": reason})
            continue
        git(tracker.repo_root, "branch", "-D", tree["branch"])
        removed.append({"bead": tree["bead"], "branch": tree["branch"]})
    return {"removed": removed, "kept": kept}


def journals(tracker: Tracker) -> list[tuple[Path, dict[str, Any]]]:
    found = []
    for path in sorted(state_dir(tracker.repo_root, tracker.actor).glob("*.journal.json")):
        try:
            found.append((path, json.loads(path.read_text(encoding="utf-8"))))
        except (OSError, json.JSONDecodeError):
            found.append((path, {"state": "unreadable"}))
    return found


def status(tracker: Tracker) -> tuple[dict[str, Any], int]:
    rows = held(tracker)
    if rows is None:
        return {"error": "tracker-unreadable", "sprint_id": tracker.actor}, 1
    trees = []
    for tree in worktrees(tracker.repo_root):
        path = Path(tree["path"])
        upstream = git(path, "rev-list", "--count", "@{upstream}..HEAD")
        trees.append({"bead": tree["bead"], "branch": tree["branch"], "dirty": bool(git(path, "status", "--porcelain")[1]),
                      "unpushed": int(upstream[1]) if upstream[0] == 0 and upstream[1].isdigit() else None})
    beads = [{"id": row["id"], "status": row.get("status"), "pr": row.get("external_ref") or None,
              "anchor": delivery_package.metadata(row).get("delivery_anchor")}
             for row in rows if row.get("issue_type") != "epic"]
    return {"sprint_id": tracker.actor, "epic": next((row["id"] for row in rows if row.get("issue_type") == "epic"), None),
            "beads": sorted(beads, key=lambda item: item["id"]), "worktrees": trees,
            "journals": [{"file": path.name, "state": journal.get("state")} for path, journal in journals(tracker)]}, 0


def finish(tracker: Tracker, *, now: datetime) -> tuple[dict[str, Any], int]:
    released, retained = [], []
    for path, journal in journals(tracker):
        if journal.get("state") != "active":
            continue
        try:
            with delivery_package.journal_lock(path):
                owner = delivery_package.validate_delivery(journal["delivery"])["owner"]
                outcome = delivery_package.release_claims(
                    delivery_package.Beads(str(tracker.repo_root), owner), journal, path, recovery=False)
            released += outcome["released"]
            retained += [{"id": member, "reason": "package-release-failed"} for member in outcome["failures"]]
        except (OSError, ValueError, RuntimeError, KeyError, subprocess.TimeoutExpired) as exc:
            retained.append({"id": path.name, "reason": f"package-release-refused:{exc}"})
    rows = held(tracker)
    if rows is None:
        return {"error": "tracker-unreadable", "sprint_id": tracker.actor, "released": released}, 1
    epics = [row["id"] for row in rows if row.get("issue_type") == "epic"]
    for row in rows:
        if row.get("issue_type") == "epic":
            continue
        meta = delivery_package.metadata(row)
        manifest = meta.get("delivery")
        if meta.get("delivery_anchor") is not None or (isinstance(manifest, dict) and manifest.get("state", "active") == "active"):
            retained.append({"id": row["id"], "reason": "package-journal-missing"})
            continue
        guard = ["--if-assignee", tracker.actor, "--assignee", ""]
        if row.get("status") == "in_progress":
            guard += ["--if-status", "in_progress", "--status", "open"]
        if tracker.bd("update", row["id"], *guard, "--json")[0] == 0:
            released.append(row["id"])
        else:
            retained.append({"id": row["id"], "reason": "release-refused"})
    trees = cleanup(tracker, now=now)
    for epic in epics:
        if tracker.bd("update", epic, "--if-assignee", tracker.actor, "--assignee", "", "--json")[0] != 0:
            retained.append({"id": epic, "reason": "epic-release-refused"})
    deregistered = tracker.registry("deregister") == 0
    return {"sprint_id": tracker.actor, "epics_released": [e for e in epics if e not in {r["id"] for r in retained}],
            "released": sorted(released), "retained": retained, "worktrees": trees,
            "deregistered": deregistered}, 1 if retained or not deregistered else 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("command", choices=("start", "status", "cleanup", "finish"))
    parser.add_argument("--repo-root", required=True, type=Path)
    parser.add_argument("--id", help="This sprint's id; required except for a fresh start.")
    parser.add_argument("--runtime", default="claude", help="start: short runtime name for a new id.")
    parser.add_argument("--epic", help="start: claim this epic instead of the best free one.")
    args = parser.parse_args()
    now = datetime.now(timezone.utc)
    repo_root = args.repo_root.resolve()
    if args.command != "start" and not args.id:
        print(json.dumps({"error": "id-required"}))
        return 1
    tracker = Tracker(repo_root, args.id or new_id(args.runtime, now))
    if args.command == "start":
        report, code = start(tracker, resume=bool(args.id), epic=args.epic, now=now)
    elif args.command == "status":
        report, code = status(tracker)
    elif args.command == "cleanup":
        report, code = {"sprint_id": tracker.actor, "worktrees": cleanup(tracker, now=now)}, 0
    else:
        report, code = finish(tracker, now=now)
    print(json.dumps(report, sort_keys=True, separators=(",", ":")))
    return code


if __name__ == "__main__":
    raise SystemExit(main())
