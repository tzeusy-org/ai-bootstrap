"""Seam tests for ledger.sh: run the real script against a fake bd and real questionnaire state."""

import json
import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
LEDGER = HERE.parent / "scripts" / "ledger.sh"
Q_SCRIPTS = HERE.parents[3] / "th-projects" / "subskills" / "user-questionnaire" / "scripts"
sys.path.insert(0, str(Q_SCRIPTS))
import questionnaire_web  # noqa: E402

# Honors --limit like bd: default 50, 0 = unlimited. 60 open beads, 3 closed.
FAKE_BD = r'''#!/usr/bin/env python3
import json, sys
a = sys.argv[1:]
assert a[0] == "list" and "--all" in a and "--brief" not in a
limit = int(a[a.index("--limit") + 1]) if "--limit" in a else 50
rows = [{"id": f"o-{i}", "status": "open", "title": f"open {i}"} for i in range(60)]
rows += [{"id": f"c-{i}", "status": "closed", "closed_at": f"2026-11-0{i}", "title": f"done {i}"}
         for i in (1, 3, 2)]
rows[60]["design"] = "unrelated notes\nAudit-key: greenfield:layer:src/core"
print(json.dumps(rows[:limit] if limit else rows))
'''


def run_ledger(tmp_path, repo, qroot, *args, expect_success=True):
    bindir = tmp_path / "bin"
    bindir.mkdir(exist_ok=True)
    bd = bindir / "bd"
    bd.write_text(FAKE_BD)
    bd.chmod(0o755)
    env = {**os.environ, "PATH": f"{bindir}{os.pathsep}{os.environ['PATH']}",
           "QUESTIONNAIRE_STATE_ROOT": str(qroot)}
    out = subprocess.run(["bash", str(LEDGER), str(repo), *args], capture_output=True, text=True, env=env)
    if expect_success:
        assert out.returncode == 0, out.stderr
    else:
        assert out.returncode != 0
        assert "apply_now:" not in out.stdout
    return out.stdout


def test_lists_every_open_bead_and_newest_closed(tmp_path):
    repo = tmp_path / "proj"
    repo.mkdir()
    reviews = repo / "docs/reviews"
    reviews.mkdir(parents=True)
    for date in ("2026-11-03", "2026-11-11"):
        (reviews / f"{date}-greenfield-delta.md").write_text(f"Audited: {date}\nprivate notes\n")
    out = run_ledger(tmp_path, repo, tmp_path / "q", "2")
    assert "Audited: 2026-11-11" in out and "Audited: 2026-11-03" not in out
    assert "private notes" not in out
    open_section = out.split("## Open / in-progress")[1].split("##")[0]
    assert len(open_section.strip().splitlines()) == 60
    closed = out.split("## Recently closed (last 2)")[1].split("##")[0].split()
    assert closed[0] == "c-3" and "c-1" not in closed
    assert "c-1\tclosed\tAudit-key: greenfield:layer:src/core" in out
    assert "unrelated notes" not in out


def test_invalid_or_failed_snapshot_stops_reconciliation(tmp_path):
    bd = tmp_path / "bd"
    valid = {"id": "b-1", "status": "open", "title": "one"}
    invalid = [{}, {**valid, "title": "  "}, {**valid, "design": False}]
    commands = ["exit 1", "exit 0", "echo null"]
    commands.extend(f"echo '{json.dumps([row])}'" for row in invalid)
    for command in commands:
        bd.write_text("#!/bin/sh\n" + command + "\n")
        bd.chmod(0o755)
        result = subprocess.run(
            ["bash", str(LEDGER), str(tmp_path)], capture_output=True,
            env={**os.environ, "PATH": f"{tmp_path}{os.pathsep}{os.environ['PATH']}"},
        )
        assert result.returncode != 0
        assert b"Prior review packets" not in result.stdout


def test_reports_answers_from_questionnaire_state_dir(tmp_path, monkeypatch):
    repo, qroot = tmp_path / "proj", tmp_path / "q"
    repo.mkdir()
    answered = qroot / "proj-2026-11-09-greenfield" / "packet.md"
    pending = qroot / "proj-2026-11-01-greenfield" / "packet.md"
    unrelated = [qroot / f"{name}-2026-11-09-greenfield" / "packet.md"
                 for name in ("other-proj", "proj-tools")]
    for p in (answered, pending, *unrelated):
        p.parent.mkdir(parents=True)
        p.write_text("# packet\n")
    monkeypatch.setenv("QUESTIONNAIRE_STATE_ROOT", str(qroot))
    state = questionnaire_web.state_dir_for(answered)
    state.mkdir(parents=True)
    (state / "answers.json").write_text(json.dumps(
        {"completed_at": "2026-11-09T10:00:00Z", "apply_now": True, "items": {"a": {}, "b": {}}}))

    out = run_ledger(tmp_path, repo, qroot).split("## Prior owner questionnaires")[1]
    assert "legacy" in out and "apply_now:" not in out
    assert "packet.md: no answers recorded" in out
    assert out.count("proj-2026-11-09-greenfield") == 1  # each packet dir listed once
    assert all(p.parent.name not in out for p in unrelated)
    checkout = tmp_path / "feature"
    checkout.mkdir()
    linked = run_ledger(tmp_path, checkout, qroot, "40", "proj")
    assert linked.split("## Prior owner questionnaires")[1] == out


def test_ledger_uses_only_submitted_decisions(tmp_path, monkeypatch):
    """An unsubmitted edit must never change the ledger's apply decision."""
    repo, qroot = tmp_path / "proj", tmp_path / "q"
    repo.mkdir()
    packet = qroot / "proj-2026-11-09-greenfield" / "packet.md"
    packet.parent.mkdir(parents=True)
    packet.write_text("# packet\n")
    monkeypatch.setenv("QUESTIONNAIRE_STATE_ROOT", str(qroot))
    state = questionnaire_web.state_dir_for(packet)
    answers = questionnaire_web.empty_answers(packet)
    answers["items"] = {"a": {"kind": "hold"}}
    answers["apply_now"] = True

    def read_summary():
        questionnaire_web.save_answers(state, answers)
        return run_ledger(tmp_path, repo, qroot).split("## Prior owner questionnaires")[1]

    draft = read_summary()
    assert "no submission" in draft and "apply_now:" not in draft
    for apply in (True, False):
        questionnaire_web.record_completion(
            answers, {"a"}, {"completed": True, "apply_now": apply}, "owner", answers["packet_sha256"]
        )
        assert f"apply_now: {json.dumps(apply)} answered: 1" in read_summary()
    answers["apply_now"] = True
    answers["items"].clear()
    summary = read_summary()
    assert "apply_now: false answered: 1" in summary and "apply_now: true" not in summary

    packet.write_text("# changed\n")
    stale = read_summary()
    assert "stale" in stale and "apply_now:" not in stale
    packet.write_text("# packet\n")

    last = answers["submissions"][-1]
    invalid_records = ["", "null", "{}"]
    for bad_snapshot in ({"items": {}, "apply_now": True}, {**last, "items": {"a": None}}):
        history = [answers["submissions"][0], bad_snapshot]
        invalid_records.append(json.dumps({**answers, "submissions": history}))
    for invalid in invalid_records:
        (state / "answers.json").write_text(invalid)
        run_ledger(tmp_path, repo, qroot, expect_success=False)


def test_unreadable_or_aliased_history_cannot_look_empty(tmp_path):
    """A broken inventory cannot establish that there are no earlier decisions."""
    repo, qroot = tmp_path / "proj", tmp_path / "q"
    repo.mkdir()
    qroot.write_text("not a directory")
    run_ledger(tmp_path, repo, qroot, expect_success=False)
    qroot.unlink()
    qroot.mkdir()
    if os.geteuid() != 0:
        qroot.chmod(0)
        try:
            run_ledger(tmp_path, repo, qroot / "unreachable", expect_success=False)
        finally:
            qroot.chmod(0o700)

    packet = qroot / "proj-2026-11-09-greenfield" / "packet.md"
    other = qroot / "other-2026-11-09-greenfield" / "packet.md"
    for path in (packet, other):
        path.parent.mkdir(parents=True)
    other.write_text("# unrelated\n")
    packet.symlink_to(other)
    run_ledger(tmp_path, repo, qroot, expect_success=False)
    packet.unlink()
    packet.write_text("# packet\n")
    (repo / "docs").mkdir()
    (repo / "docs/reviews").write_text("not a directory")
    run_ledger(tmp_path, repo, qroot, expect_success=False)
