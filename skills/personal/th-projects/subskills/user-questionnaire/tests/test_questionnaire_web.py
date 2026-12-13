from __future__ import annotations

import http.client
import importlib.util
import json
import subprocess
import sys
import threading
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest


SCRIPTS = Path(__file__).parents[1] / "scripts"
FIXTURE = Path(__file__).parent / "fixtures" / "review-ready.md"


def _load(name: str):
    if str(SCRIPTS) not in sys.path:
        sys.path.insert(0, str(SCRIPTS))
    spec = importlib.util.spec_from_file_location(name, SCRIPTS / f"{name}.py")
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


@pytest.fixture(scope="module")
def web():
    return _load("questionnaire_web")


@pytest.fixture(scope="module")
def validator():
    return _load("validate_questionnaire")


@pytest.fixture
def packet(tmp_path: Path) -> Path:
    target = tmp_path / "packet.md"
    target.write_text(FIXTURE.read_text(encoding="utf-8"), encoding="utf-8")
    return target


@pytest.fixture
def state_dir(tmp_path: Path) -> Path:
    return tmp_path / "state"


def _answers(web, packet: Path, kind: str, choice: str = "", note: str = "", completed: bool = True):
    answers = web.empty_answers(packet)
    answers["items"]["dec-auth"] = {
        "kind": kind,
        "choice": choice,
        "note": note,
        "recorded_at": "2026-10-21T10:00:00+00:00",
        "actor": "owner via questionnaire web form (test)",
    }
    answers["completed_at"] = "2026-10-21T10:05:00+00:00" if completed else None
    answers["apply_now"] = True
    return answers


def test_state_dir_is_derived_deterministically_from_packet_path(web, packet, monkeypatch, tmp_path):
    monkeypatch.setenv("QUESTIONNAIRE_STATE_ROOT", str(tmp_path / "root"))
    first = web.state_dir_for(packet)
    assert first == web.state_dir_for(Path(str(packet)))
    assert first.parent == tmp_path / "root"
    assert first.name.startswith("packet-")


# ── answer model ─────────────────────────────────────────────────────────────


OPTIONS = {"dec-auth": {"A", "B"}}


def test_record_answer_validates_and_clears(web, packet):
    answers = web.empty_answers(packet)
    with pytest.raises(web.AnswerError, match="unknown item"):
        web.record_answer(answers, OPTIONS, {"id": "nope", "kind": "pick", "choice": "A"}, "t", "d")
    with pytest.raises(web.AnswerError, match="one of this item's options: A, B"):
        web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": "pick", "choice": "D"}, "t", "d")
    web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": "hold", "choice": "A", "note": " later "}, "t", "d")
    assert answers["items"]["dec-auth"]["choice"] == "" and answers["items"]["dec-auth"]["note"] == "later"
    assert answers["packet_sha256"] == "d", "the first answer pins the packet version being read"
    web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": None}, "t", "d")
    assert answers["items"] == {}


def test_completion_requires_every_answer_a_described_edit_and_the_apply_choice(web, packet):
    answers = web.empty_answers(packet)
    ids = set(OPTIONS)
    with pytest.raises(web.AnswerError, match="unanswered: dec-auth"):
        web.record_completion(answers, ids, {"completed": True}, "t", "d")
    web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": "edit", "choice": ""}, "t", "d")
    with pytest.raises(web.AnswerError, match="describe the edited option"):
        web.record_completion(answers, ids, {"completed": True}, "t", "d")
    web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": "edit", "choice": "A, minus the migration"}, "t", "d")
    with pytest.raises(web.AnswerError, match="apply question"):
        web.record_completion(answers, ids, {"completed": True}, "t", "d")
    with pytest.raises(web.AnswerError, match="true or false"):
        web.record_completion(answers, ids, {"apply_now": "yes"}, "t", "d")
    web.record_completion(answers, ids, {"apply_now": False, "completed": True}, "t", "d")
    assert answers["completed_at"] and answers["apply_now"] is False
    assert [s["seq"] for s in answers["submissions"]] == [1]


def test_repeat_submissions_snapshot_each_change_and_refuse_an_empty_one(web, packet):
    answers = web.empty_answers(packet)
    ids = set(OPTIONS)
    web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": "pick", "choice": "A"}, "t", "d")
    web.record_completion(answers, ids, {"apply_now": False, "completed": True}, "t", "d")
    with pytest.raises(web.AnswerError, match="nothing changed"):
        web.record_completion(answers, ids, {"completed": True}, "t", "d")
    # Answers stay editable after a submit; the snapshot keeps what was sent.
    web.record_answer(answers, OPTIONS, {"id": "dec-auth", "kind": "pick", "choice": "B", "note": "on reflection"}, "t", "d")
    assert answers["submissions"][0]["items"]["dec-auth"]["choice"] == "A"
    assert web.submitted_items(answers)["dec-auth"]["choice"] == "A", "drafts after a submit are not yet submitted"
    web.record_completion(answers, ids, {"completed": True}, "t", "d")
    assert [s["seq"] for s in answers["submissions"]] == [1, 2]
    web.record_completion(answers, ids, {"completed": False}, "t", "d")  # older pages' reopen is a no-op
    assert answers["completed_at"]


def _submit(web, answers, item_answers: dict, apply_now: bool = False) -> None:
    opts = {"dec-auth": {"A", "B"}, "dec-two": {"A", "B"}}
    for item_id, body in item_answers.items():
        web.record_answer(answers, opts, {"id": item_id, **body}, "t", "d")
    web.record_completion(answers, set(answers["items"]), {"apply_now": apply_now, "completed": True}, "t", "d")


def test_submission_delta_lists_only_changed_items_and_merges_undelivered_submits(web, packet):
    answers = web.empty_answers(packet)
    order = ["dec-auth", "dec-two"]
    assert web.submission_delta(answers, 0, order) is None
    _submit(web, answers, {"dec-auth": {"kind": "pick", "choice": "A"}, "dec-two": {"kind": "hold", "note": "later"}})
    first = web.submission_delta(answers, 0, order)
    assert list(first["changed"]) == order and first["apply_now"] is False and first["unchanged"] == 0
    assert web.submission_delta(answers, 1, order) is None
    _submit(web, answers, {"dec-two": {"kind": "pick", "choice": "B"}})
    _submit(web, answers, {"dec-two": {"kind": "pick", "choice": "B", "note": "fine"}}, apply_now=True)
    delta = web.submission_delta(answers, 1, order)
    assert delta["seq"] == 3 and delta["since"] == 1 and delta["collapsed"] == 2
    assert delta["changed"] == {"dec-two": {"kind": "pick", "choice": "B", "note": "fine", "was": "hold"}}
    assert delta["apply_now"] is True and delta["unchanged"] == 1
    _submit(web, answers, {"dec-auth": {"kind": "pick", "choice": "B"}}, apply_now=True)
    assert "apply_now" not in web.submission_delta(answers, 3, order), "an unchanged apply answer is omitted"


def test_watch_delivers_each_submission_once_as_a_delta(web, packet, state_dir, capsys):
    answers = web.empty_answers(packet)
    _submit(web, answers, {"dec-auth": {"kind": "pick", "choice": "A"}})
    web.save_answers(state_dir, answers)
    argv = ["watch", str(packet), "--state-dir", str(state_dir), "--interval", "0.05"]
    assert web.main(argv) == 0
    out = capsys.readouterr().out
    delta = json.loads(out.splitlines()[0].removeprefix("QUESTIONNAIRE_SUBMISSION "))
    assert delta["seq"] == 1 and list(delta["changed"]) == ["dec-auth"]
    assert web.main(argv + ["--timeout", "1"]) == 3, "an already-delivered submission does not poke again"
    capsys.readouterr()
    answers = web.load_answers(state_dir, packet)
    _submit(web, answers, {"dec-auth": {"kind": "reject", "note": "no"}})
    web.save_answers(state_dir, answers)
    assert web.main(argv) == 0
    delta = json.loads(capsys.readouterr().out.splitlines()[0].removeprefix("QUESTIONNAIRE_SUBMISSION "))
    assert delta["since"] == 1 and delta["changed"]["dec-auth"] == {"kind": "reject", "note": "no", "was": "pick A"}


def test_watch_ingest_writes_the_packet_and_reports_one_line(web, packet, state_dir, capsys):
    answers = web.empty_answers(packet)
    _submit(web, answers, {"dec-auth": {"kind": "edit", "choice": "A minus the migration"}})
    answers["packet_sha256"] = web.packet_digest(packet)
    web.save_answers(state_dir, answers)
    assert web.main(["watch", str(packet), "--state-dir", str(state_dir), "--ingest"]) == 0
    lines = capsys.readouterr().out.splitlines()
    assert len(lines) == 2 and lines[0].startswith("QUESTIONNAIRE_SUBMISSION ")
    assert json.loads(lines[1].removeprefix("QUESTIONNAIRE_INGEST ")) == {"written": True, "needs_rework": ["dec-auth"]}
    assert "**Decision state:** Needs-rework" in packet.read_text(encoding="utf-8")


@pytest.mark.parametrize("apply_now", [True, False])
def test_apply_choice_before_first_item_pins_the_packet(web, packet, state_dir, post, apply_now):
    """A new question must not inherit a prior apply decision."""
    assert post("complete", {"apply_now": apply_now})[0] == 200
    original = web.load_answers(state_dir, packet)
    packet.write_text(packet.read_text().replace("A. Shared authority", "A. Revised authority"))
    assert post("answer", {"id": "dec-auth", "kind": "pick", "choice": "A"})[0] == 409
    assert post("complete", {"apply_now": not apply_now})[0] == 409
    assert web.load_answers(state_dir, packet) == original


def test_changed_packet_cannot_replace_or_rebind_a_submission(web, packet, state_dir, post):
    """A choice submitted on one version must never authorize another."""
    pick = {"id": "dec-auth", "kind": "pick"}
    assert post("answer", {**pick, "choice": "A"})[0] == 200
    assert post("complete", {"apply_now": False, "completed": True})[0] == 200
    original = packet.read_text()
    saved = web.load_answers(state_dir, packet)
    packet.write_text(original.replace("B. Local authority", "B. Different authority"))
    assert post("answer", {"id": "dec-auth", "kind": None})[0] == 409
    assert post("answer", {**pick, "choice": "B"})[0] == 409
    assert post("complete", {"apply_now": True, "completed": True})[0] == 409
    assert web.load_answers(state_dir, packet) == saved
    assert web.ingest_locked(packet, state_dir, dry_run=True)[0] == 4

    packet.write_text(original)
    code, result = web.ingest_locked(packet, state_dir)
    assert code == 0 and result["apply_now"] is False
    assert "- Choice: A" in packet.read_text()


def test_ingest_reports_apply_only_for_a_complete_submission(web, packet, state_dir):
    """Drafts and pre-snapshot records have no stable apply instruction."""
    answers = _answers(web, packet, "pick", "A")
    del answers["submissions"]
    web.save_answers(state_dir, answers)
    code, result = web.ingest_locked(packet, state_dir, dry_run=True)
    assert code == 0 and result["apply_now"] is None

    web.record_completion(answers, set(OPTIONS), {"completed": True}, "owner", web.packet_digest(packet))
    web.save_answers(state_dir, answers)
    code, result = web.ingest_locked(packet, state_dir, dry_run=True, partial=True)
    assert code == 0 and result["apply_now"] is None
    code, result = web.ingest_locked(packet, state_dir, dry_run=True)
    assert code == 0 and result["apply_now"] is True


def test_ingest_uses_the_latest_submission_not_later_drafts(web, packet, state_dir):
    answers = web.empty_answers(packet)
    _submit(web, answers, {"dec-auth": {"kind": "pick", "choice": "A"}})
    web.record_answer(answers, {"dec-auth": {"A", "B"}}, {"id": "dec-auth", "kind": "pick", "choice": "B"}, "t", "d")
    answers["packet_sha256"] = web.packet_digest(packet)
    web.save_answers(state_dir, answers)
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir)]) == 0
    assert "- Choice: A" in packet.read_text(encoding="utf-8")


# ── ingest ───────────────────────────────────────────────────────────────────


@pytest.mark.parametrize(
    "kind,choice,note,state,choice_prefix",
    [
        ("pick", "A", "", "Agreed", "A"),
        ("hold", "", "wait for the migration", "Held", "Held: wait for the migration"),
        ("reject", "", "", "Rejected", "Rejected: owner rejected"),
        ("edit", "A but without migration", "", "Needs-rework", "Edited: A but without migration"),
    ],
)
def test_ingest_writes_owner_record_and_state(web, validator, packet, kind, choice, note, state, choice_prefix):
    text = packet.read_text(encoding="utf-8")
    new_text, log = web.apply_answers_to_packet(text, _answers(web, packet, kind, choice, note))
    assert log and state in log[0]
    assert f"**Decision state:** {state}" in new_text
    assert f"| `dec-auth` | P1 | {state} |" in new_text
    assert f"- Status: {state}" in new_text
    assert f"- Choice: {choice_prefix}" in new_text
    assert "- Recorded at: 2026-10-21T10:00:00+00:00" in new_text
    assert validator.validate_packet(new_text) == []
    if state == "Needs-rework":
        assert "- Post-answer review: Pending" in new_text
        assert validator.validate_packet(new_text, require_review_ready=True)
    else:
        assert validator.validate_packet(new_text, require_review_ready=True) == []


def test_ingest_keeps_an_author_named_canonical_destination(web, packet):
    text = packet.read_text(encoding="utf-8").replace(
        "- Canonical destination: Pending owner response", "- Canonical destination: `/th-projects` beads-writer"
    )
    new_text, _ = web.apply_answers_to_packet(text, _answers(web, packet, "pick", "A"))
    assert "- Canonical destination: `/th-projects` beads-writer" in new_text


def test_ingest_writes_owner_text_verbatim_even_with_regex_escapes(web, packet):
    new_text, _ = web.apply_answers_to_packet(packet.read_text(encoding="utf-8"), _answers(web, packet, "hold", "", r"after \1 and \g<0>"))
    assert r"- Choice: Held: after \1 and \g<0>" in new_text


def test_multiline_owner_text_stays_inside_its_field_across_reingest(web, validator, packet):
    note = "until Q1:\n- name the repo\n\n#### Evidence\n- move the beads"
    first, _ = web.apply_answers_to_packet(packet.read_text(encoding="utf-8"), _answers(web, packet, "hold", "", note))
    assert "- Choice: Held: until Q1:\n  - name the repo\n  #### Evidence\n  - move the beads\n" in first
    assert validator.validate_packet(first) == []
    second, _ = web.apply_answers_to_packet(first, _answers(web, packet, "hold", "", "later\nre-ask"))
    record = validator.subsection(second, "Owner decision record")
    assert "- Choice: Held: later\n  re-ask\n- Owner edits: None" in record
    assert "name the repo" not in second and second.count("#### Evidence") == 1


def test_owner_words_that_look_like_placeholders_are_valid(web, validator, packet):
    new_text, _ = web.apply_answers_to_packet(packet.read_text(encoding="utf-8"), _answers(web, packet, "hold", "", "TBD after <MIGRATION>"))
    assert validator.validate_packet(new_text) == []
    assert validator.validate_packet(new_text.replace("Choose the sole credential authority.", "TBD"))  # authors still can't
    unanswered = packet.read_text(encoding="utf-8").replace("- Choice: Pending owner response", "- Choice: TODO pick later")
    assert "unresolved placeholder `TODO`" in validator.validate_packet(unanswered)


def test_ingest_never_writes_a_packet_that_fails_validation(web, packet, state_dir, capsys):
    broken = packet.read_text(encoding="utf-8").replace("- `spec.md:42`\n", "")
    packet.write_text(broken, encoding="utf-8")
    web.save_answers(state_dir, _answers(web, packet, "pick", "A"))
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir)]) == 1
    result = json.loads(capsys.readouterr().out)
    assert result["validator_errors"] and result["written"] is False
    assert packet.read_text(encoding="utf-8") == broken


def test_ingest_cli_refuses_unsubmitted_and_changed_packets(web, packet, state_dir):
    web.save_answers(state_dir, _answers(web, packet, "pick", "A", completed=False))
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir)]) == 3
    web.save_answers(state_dir, _answers(web, packet, "pick", "A"))
    packet.write_text(packet.read_text(encoding="utf-8") + "\n", encoding="utf-8")
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir)]) == 4
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir), "--force"]) == 0
    assert "**Decision state:** Agreed" in packet.read_text(encoding="utf-8")
    saved = json.loads((state_dir / "answers.json").read_text())
    assert saved["packet_sha256"] == web.packet_digest(packet)
    assert saved["ingested_at"]


# ── server ───────────────────────────────────────────────────────────────────


def _call(url: str, body: dict | None = None):
    req = Request(url, data=json.dumps(body).encode() if body is not None else None,
                  headers={"Content-Type": "application/json"}, method="POST" if body is not None else "GET")
    try:
        with urlopen(req, timeout=5) as r:
            return r.status, r.read()
    except HTTPError as error:
        return error.code, error.read()


@pytest.fixture
def server(web, packet, state_dir):
    state_dir.mkdir()
    httpd = web.make_server(packet, state_dir, "127.0.0.1", 0, token="tok")
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    yield f"http://127.0.0.1:{httpd.server_address[1]}"
    httpd.shutdown()
    httpd.server_close()


@pytest.fixture
def post(web, packet, server):
    """Send from a freshly loaded page, using the currently displayed version."""
    def send(route, body):
        return _call(f"{server}/q/tok/api/{route}", {**body, "packet_sha256": web.packet_digest(packet)})
    return send


def test_server_gates_on_token_and_persists_each_answer(web, packet, state_dir, server, post):
    status, page = _call(f"{server}/q/tok/")
    assert status == 200 and b'id="item-dec-auth"' in page
    assert _call(f"{server}/q/wrong/")[0] == 404
    assert _call(f"{server}/q/tokx/")[0] == 404, "a token prefix is not the token"
    assert _call(f"{server}/health")[0] == 404
    status, body = post("answer", {"id": "dec-auth", "kind": "pick", "choice": "B", "note": "n"})
    assert status == 200 and json.loads(body)["packet_sha256"] == web.packet_digest(packet)
    assert json.loads((state_dir / "answers.json").read_text())["items"]["dec-auth"]["choice"] == "B"
    status, body = post("answer", {"id": "dec-auth", "kind": "pick", "choice": "Z"})
    assert status == 409 and "A, B" in json.loads(body)["error"]
    assert post("complete", {"completed": True})[0] == 409, "apply question unanswered"
    status, body = post("complete", {"apply_now": False, "completed": True})
    assert status == 200 and json.loads(body)["answers"]["completed_at"]
    assert not list(state_dir.glob(".answers.json.*.tmp"))
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir)]) == 0
    assert "- Choice: B — n" in packet.read_text(encoding="utf-8")


def test_server_reads_state_from_disk_so_ingest_and_server_agree(web, packet, state_dir, server, post):
    post("answer", {"id": "dec-auth", "kind": "pick", "choice": "A"})
    post("complete", {"apply_now": True, "completed": True})
    assert web.main(["ingest", str(packet), "--state-dir", str(state_dir)]) == 0
    _, body = _call(f"{server}/q/tok/api/state")
    assert json.loads(body)["answers"]["ingested_at"], "server serves the ingested state, not a stale in-memory copy"
    _, page = _call(f"{server}/q/tok/")
    assert b"The packet changed" not in page


def test_server_writes_wait_for_the_shared_answers_lock(web, state_dir, post):
    done = threading.Event()
    with web.answers_lock(state_dir):  # what a concurrent `ingest` holds
        worker = threading.Thread(
            target=lambda: (post("answer", {"id": "dec-auth", "kind": "pick", "choice": "A"}), done.set())
        )
        worker.start()
        assert not done.wait(0.3), "the server wrote answers.json while another process held the lock"
    assert done.wait(5)
    assert json.loads((state_dir / "answers.json").read_text())["items"]["dec-auth"]["choice"] == "A"


def test_server_rejects_missing_version_and_invalid_bodies(server):
    assert _call(f"{server}/q/tok/api/answer", {"id": "dec-auth", "kind": "hold"})[0] == 409
    assert _call(f"{server}/q/tok/api/answer", {"id": "dec-auth", "note": "x" * 70_000})[0] == 413
    assert _call(f"{server}/q/tok/api/answer", ["not", "an", "object"])[0] == 400


def test_serve_refuses_a_packet_that_is_not_review_ready(web, packet, state_dir, capsys):
    packet.write_text(packet.read_text(encoding="utf-8").replace("Review-ready", "Draft"), encoding="utf-8")
    assert web.main(["serve", str(packet), "--state-dir", str(state_dir)]) == 2
    assert "not ready for owner review" in capsys.readouterr().err
    assert not (state_dir / "server.json").exists()


def test_daemon_serve_is_idempotent_and_stop_terminates_it(web, packet, state_dir, capsys):
    argv = ["serve", str(packet), "--state-dir", str(state_dir), "--bind", "127.0.0.1", "--host", "localhost"]
    assert web.main(argv) == 0
    first = json.loads(capsys.readouterr().out.splitlines()[0])
    assert first["url"].startswith("http://localhost:") and not first["reused"]
    assert web.main(argv) == 0
    second = json.loads(capsys.readouterr().out.splitlines()[0])
    assert second["pid"] == first["pid"] and second["reused"]
    status, _ = _call(first["url"].replace("localhost", "127.0.0.1"))
    assert status == 200
    assert web.main(["stop", str(packet), "--state-dir", str(state_dir)]) == 0
    assert not web._pid_alive(first["pid"])
    assert not (state_dir / "server.json").exists()
    assert web.main(["stop", str(packet), "--state-dir", str(state_dir)]) == 0  # no server: still exit 0


class _FakeRun:
    """A subprocess.run stand-in: canned tailscale replies, every command recorded."""

    def __init__(self, status: dict | None, serve_rc: int = 0, missing: bool = False):
        self.status, self.serve_rc, self.missing, self.calls = status, serve_rc, missing, []

    def __call__(self, cmd, **_):
        self.calls.append(cmd)
        if self.missing:
            raise FileNotFoundError("tailscale")
        if cmd[:2] == ["tailscale", "status"]:
            return subprocess.CompletedProcess(cmd, 0 if self.status is not None else 1, json.dumps(self.status or {}), "")
        return subprocess.CompletedProcess(cmd, self.serve_rc, "", "")


# Documentation-range values: the repo's PII guard rejects anything shaped like a real tailnet name or CGNAT address.
_TS = {"Self": {"DNSName": "node.tail.example.", "TailscaleIPs": ["203.0.113.9", "fd7a::9"]}, "CertDomains": ["node.tail.example"]}


def test_public_address_fronts_https_via_tailscale_serve_else_the_ipv4(web, monkeypatch):
    monkeypatch.delenv("QUESTIONNAIRE_HOST", raising=False)
    run = _FakeRun(_TS)
    assert web.public_address(4321, "/q/tok", bind="0.0.0.0", host=None, allow_serve=True, run=run) == (
        "https://node.tail.example/questionnaire-4321/q/tok/", "/questionnaire-4321")
    assert run.calls[-1] == ["tailscale", "serve", "--bg", "--yes", "--set-path", "/questionnaire-4321", "http://127.0.0.1:4321"]
    ipv4 = ("http://203.0.113.9:4321/q/tok/", None)
    kw = dict(bind="0.0.0.0", host=None, allow_serve=True)
    assert web.public_address(4321, "/q/tok", **{**kw, "allow_serve": False}, run=_FakeRun(_TS)) == ipv4
    assert web.public_address(4321, "/q/tok", **kw, run=_FakeRun({**_TS, "CertDomains": []})) == ipv4
    assert web.public_address(4321, "/q/tok", **kw, run=_FakeRun(_TS, serve_rc=1)) == ipv4, "a failed mount falls back"
    assert web.public_address(4321, "/q/tok", **{**kw, "host": "h.example"}, run=_FakeRun(_TS)) == ("http://h.example:4321/q/tok/", None)
    url, path = web.public_address(4321, "/q/tok", **kw, run=_FakeRun(None, missing=True))
    assert url.startswith("http://") and url.endswith(":4321/q/tok/") and ".ts.net" not in url and path is None


def test_tailscale_serve_unmounts_with_off_and_survives_a_missing_binary(web):
    run = _FakeRun(_TS)
    assert web.tailscale_serve("/questionnaire-1", None, run=run)
    assert run.calls == [["tailscale", "serve", "--bg", "--yes", "--set-path", "/questionnaire-1", "off"]]
    assert not web.tailscale_serve("/questionnaire-1", "http://127.0.0.1:1", run=_FakeRun(None, missing=True))


def test_stop_releases_the_recorded_serve_path(web, packet, state_dir, capsys, monkeypatch):
    argv = ["serve", str(packet), "--state-dir", str(state_dir), "--bind", "127.0.0.1", "--host", "localhost"]
    assert web.main(argv) == 0
    info = json.loads((state_dir / "server.json").read_text())
    assert info["serve_path"] is None, "an explicit host never mounts a serve path"
    info["serve_path"] = "/questionnaire-test"
    (state_dir / "server.json").write_text(json.dumps(info))
    released = []
    monkeypatch.setattr(web, "tailscale_serve", lambda path, target, run=None: released.append((path, target)) or True)
    assert web.main(["stop", str(packet), "--state-dir", str(state_dir)]) == 0
    assert released == [("/questionnaire-test", None)]


def test_token_url_without_trailing_slash_redirects_relatively(server):
    host, port = server.removeprefix("http://").split(":")
    conn = http.client.HTTPConnection(host, int(port), timeout=5)
    conn.request("GET", "/q/tok")
    response = conn.getresponse()
    assert response.status == 301 and response.getheader("Location") == "tok/"
    conn.request("GET", "/q/tok/")
    html = conn.getresponse().read().decode()
    assert '"api": "api"' in html and '"/q/tok/api"' not in html, "the page's API base is relative"


def test_daemon_argv_keeps_user_values_that_start_with_a_dash(web, packet, state_dir, monkeypatch):
    """A user --token/--host beginning with "-" must reach the child unchanged (aib-4tb5)."""
    import argparse

    args = argparse.Namespace(bind="127.0.0.1", port=0, host="-host", token="-tok", no_tailscale_serve=True)
    cmd = web.daemon_command(args, packet, state_dir)
    seen = {}
    monkeypatch.setattr(web, "cmd_serve", lambda parsed: seen.update(vars(parsed)) or 0)
    assert web.main(cmd[2:]) == 0
    assert (seen["token"], seen["host"], seen["foreground"]) == ("-tok", "-host", True)
    assert Path(seen["state_dir"]) == state_dir
