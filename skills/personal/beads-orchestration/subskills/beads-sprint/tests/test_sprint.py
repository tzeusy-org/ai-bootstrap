#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.11"
# dependencies = []
# ///
"""Behavioral tests for sprint start, status, cleanup and finish."""

from __future__ import annotations

import importlib.util
import subprocess
import sys
import tempfile
import threading
import unittest
from datetime import datetime, timezone
from pathlib import Path

SCRIPTS = Path(__file__).resolve().parents[1] / "scripts"
sys.path.insert(0, str(SCRIPTS))
spec = importlib.util.spec_from_file_location("sprint", SCRIPTS / "sprint.py")
assert spec is not None and spec.loader is not None
sprint = importlib.util.module_from_spec(spec)
spec.loader.exec_module(sprint)

NOW = datetime(2026, 12, 6, 4, 0, tzinfo=timezone.utc)
LIVE = {"expires_at": "2026-12-06T05:00:00Z"}


def bead(bead_id, *, parent=None, status="open", priority=2, issue_type="task", assignee="", metadata=None):
    return {"id": bead_id, "title": bead_id, "parent": parent, "status": status, "priority": priority,
            "issue_type": issue_type, "assignee": assignee, "labels": [], "external_ref": None,
            "created_at": "2026-10-01T00:00:00Z", "dependencies": [], "metadata": metadata or {}}


class Store:
    """One shared tracker; `update` is the compare-and-swap real bd provides."""

    def __init__(self, rows, kv=None):
        self.rows = {row["id"]: row for row in rows}
        self.kv = dict(kv or {})
        self.lock = threading.Lock()
        self.merged: dict[str, str] = {}


class FakeTracker(sprint.Tracker):
    def __init__(self, store, repo_root, actor):
        super().__init__(Path(repo_root), actor)
        self.store = store

    def bd(self, *args):
        store = self.store
        with store.lock:
            if args[:2] == ("kv", "list"):
                return 0, dict(store.kv)
            if args[0] == "show":
                return (0, [store.rows[args[1]]]) if args[1] in store.rows else (1, None)
            if args[0] == "list":
                return 0, [row for row in store.rows.values()
                           if row["assignee"] == args[args.index("--assignee") + 1] and row["status"] != "closed"]
            assert args[0] == "update", args
            row, flags = store.rows[args[1]], list(args[2:])
            value = lambda flag: flags[flags.index(flag) + 1] if flag in flags else None
            if value("--if-assignee") is not None and row["assignee"] != value("--if-assignee"):
                return 13, None
            if value("--if-status") is not None and row["status"] != value("--if-status"):
                return 13, None
            if value("--assignee") is not None:
                row["assignee"] = value("--assignee")
            if value("--status") is not None:
                row["status"] = value("--status")
            return 0, [row]

    def registry(self, command, *extra):
        with self.store.lock:
            key = "beads.coordinator." + self.actor
            if command == "deregister":
                self.store.kv.pop(key, None)
                return 0
            if "--startup" in extra and key in self.store.kv:
                return 3
            self.store.kv[key] = dict(LIVE)
            return 0

    def snapshot(self):
        with self.store.lock:
            live = [dict(row) for row in self.store.rows.values() if row["status"] != "closed"]
            children = lambda epic: [row for row in live if row["parent"] == epic]
            return {"live": live, "kv": dict(self.store.kv),
                    "ready": [row for row in live if row["status"] == "open" and row["issue_type"] != "epic" and not row["assignee"]],
                    "epics": [{"epic": row, "total_children": len(children(row["id"])), "closed_children": 0}
                              for row in live if row["issue_type"] == "epic"]}, None

    def merged_head(self, branch):
        return self.store.merged.get(branch)


def backlog(epics=3):
    rows = []
    for index in range(epics):
        rows += [bead(f"bd-e{index}", issue_type="epic", priority=index + 1), bead(f"bd-e{index}.1", parent=f"bd-e{index}")]
    return rows + [bead("bd-solo")]


class StartTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)

    def start(self, store, actor, **options):
        return sprint.start(FakeTracker(store, self.tmp.name, actor), now=NOW, **{"resume": False, "epic": None, **options})

    def test_sessions_started_together_each_win_a_different_epic_in_rank_order(self):
        store, reports = Store(backlog()), {}
        def launch(actor):
            reports[actor] = self.start(store, actor)[0]
        threads = [threading.Thread(target=launch, args=(f"coordinator:s{index}",)) for index in range(4)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        claimed = sorted(report["epic"] for report in reports.values() if report["epic"])
        self.assertEqual(claimed, ["bd-e0", "bd-e1", "bd-e2"])
        self.assertEqual(sum(report["loose"] for report in reports.values()), 1)  # the fourth works standalone beads
        self.assertTrue(all(store.rows[epic]["status"] == "open" for epic in claimed))
        self.assertEqual(self.start(store, "coordinator:first-alone-would")[0]["epic"], None)

    def test_first_session_takes_the_best_epic_and_resume_returns_it_without_claiming_more(self):
        store = Store(backlog())
        first, code = self.start(store, "coordinator:a")
        self.assertEqual((code, first["epic"], first["budget"]), (0, "bd-e0", 4))
        again, code = self.start(store, "coordinator:a", resume=True)
        self.assertEqual((code, again["epic"], again["resumed"]), (0, "bd-e0", True))
        self.assertEqual([row["id"] for row in store.rows.values() if row["assignee"] == "coordinator:a"], ["bd-e0"])
        self.assertEqual(self.start(store, "coordinator:a")[1], 3)  # a second launch needs its own id

    def test_dead_holders_epic_is_adopted_and_a_live_holders_is_not(self):
        store = Store(backlog(epics=1), kv={"beads.coordinator.coordinator:peer": LIVE})
        store.rows["bd-e0"]["assignee"] = "coordinator:peer"
        self.assertTrue(self.start(store, "coordinator:a")[0]["loose"])
        self.assertTrue(self.start(store, "coordinator:b", epic="bd-e0")[0]["loose"])
        del store.kv["beads.coordinator.coordinator:peer"]
        adopted = self.start(store, "coordinator:c")[0]
        self.assertEqual((adopted["epic"], adopted["adopted_from"]), ("bd-e0", "coordinator:peer"))


class ExitTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name).resolve()
        self.git("init", "-q", "-b", "main")
        self.git("-c", "user.name=t", "-c", "user.email=t@example.invalid", "commit", "-q", "--allow-empty", "-m", "base")

    def git(self, *args, cwd=None):
        return subprocess.run(["git", *args], cwd=cwd or self.root, capture_output=True, text=True, check=True).stdout.strip()

    def worktree(self, bead_id):
        path = self.root / ".worktrees" / "parallel-agents" / bead_id
        self.git("worktree", "add", "-q", "-b", f"agent/{bead_id}", str(path), "main")
        return path

    def test_only_a_merged_clean_published_worktree_is_removed(self):
        me, peer = "coordinator:me", "coordinator:peer"
        store = Store([bead(name) for name in ("bd-merged", "bd-open", "bd-dirty", "bd-ahead", "bd-peer")],
                      kv={"beads.coordinator." + peer: {"expires_at": "2026-12-06T05:00:00Z"}})
        store.rows["bd-peer"]["assignee"] = peer
        paths = {name: self.worktree(name) for name in store.rows}
        head = self.git("rev-parse", "HEAD")
        store.merged = {f"agent/{name}": head for name in ("bd-merged", "bd-dirty", "bd-peer")}
        store.merged["agent/bd-ahead"] = "0" * 40
        (paths["bd-dirty"] / "notes.txt").write_text("unpublished")
        result = sprint.cleanup(FakeTracker(store, self.root, me), now=NOW)
        self.assertEqual(result["removed"], [{"bead": "bd-merged", "branch": "agent/bd-merged"}])
        self.assertEqual({item["bead"]: item["reason"] for item in result["kept"]}, {
            "bd-open": "pr-not-merged", "bd-dirty": "uncommitted-or-untracked-files",
            "bd-ahead": "head-differs-from-merged-pr", "bd-peer": "held-by-live-peer"})
        self.assertFalse(paths["bd-merged"].exists())
        self.assertEqual(self.git("branch", "--list", "agent/bd-merged"), "")
        self.assertEqual((paths["bd-dirty"] / "notes.txt").read_text(), "unpublished")

    def test_finish_releases_claims_and_the_epic_but_never_a_package_without_its_journal(self):
        me = "coordinator:me"
        store = Store([bead("bd-e", issue_type="epic", assignee=me),
                       bead("bd-run", parent="bd-e", status="in_progress", assignee=me),
                       bead("bd-pr", parent="bd-e", status="blocked", assignee=me),
                       bead("bd-pkg", parent="bd-e", status="in_progress", assignee=me, metadata={"delivery_anchor": "bd-pkg"}),
                       bead("bd-theirs", status="in_progress", assignee="coordinator:peer")],
                      kv={"beads.coordinator." + me: LIVE})
        tracker = FakeTracker(store, self.root, me)
        before, _ = sprint.status(tracker)
        self.assertEqual((before["epic"], [item["id"] for item in before["beads"]]), ("bd-e", ["bd-pkg", "bd-pr", "bd-run"]))
        report, code = sprint.finish(tracker, now=NOW)
        self.assertEqual(code, 1)  # something was retained, so the exit is not clean
        self.assertEqual(report["released"], ["bd-pr", "bd-run"])
        self.assertEqual(report["retained"], [{"id": "bd-pkg", "reason": "package-journal-missing"}])
        rows = store.rows
        self.assertEqual((rows["bd-run"]["status"], rows["bd-run"]["assignee"]), ("open", ""))
        self.assertEqual((rows["bd-pr"]["status"], rows["bd-pr"]["assignee"]), ("blocked", ""))
        self.assertEqual((rows["bd-pkg"]["status"], rows["bd-pkg"]["assignee"]), ("in_progress", me))
        self.assertEqual((rows["bd-e"]["assignee"], rows["bd-theirs"]["assignee"]), ("", "coordinator:peer"))
        self.assertTrue(report["deregistered"])
        self.assertNotIn("beads.coordinator." + me, store.kv)


if __name__ == "__main__":
    unittest.main()
