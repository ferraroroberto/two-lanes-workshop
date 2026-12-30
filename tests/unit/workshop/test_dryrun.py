"""The dry-run harness with a stand-in for the Copilot CLI: sessions, records, budget and resume."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Optional

import pytest

from src.workshop import rounds, setup_command
from src.workshop.dryrun import answers, copilot, factory, run
from src.workshop.dryrun.copilot import GO_AHEAD, UNKNOWN, Call, Prompt
from src.workshop.dryrun.records import load_json
from src.workshop.judge.model import FAILED, PASSED, Outcome
from src.workshop.judge.packs import STEP0
from src.workshop.lanes import git
from src.workshop.shop import WorkshopError


class Killed(Exception):
    """Stands for the harness being stopped mid-run."""


class FakeAgent:
    """Edits the lane a little and reports cumulative session usage, as the CLI does."""

    def __init__(self, kill_at: Optional[str] = None, ask_at: tuple[str, ...] = (),
                 offline_at: Optional[str] = None) -> None:
        self.kill_at, self.ask_at, self.offline_at = kill_at, ask_at, offline_at
        self.calls: list[tuple[str, Prompt]] = []
        self.totals: dict[str, int] = {}

    def __call__(self, prompt: Prompt, *, name: str, lane: Path, folder: Path, env: dict, model: str,
                 timeout: float) -> Call:
        if name == self.kill_at:
            raise Killed(name)
        self.calls.append((name, prompt))
        if name == self.offline_at:
            (folder / f"{name}.stderr.txt").write_text("Error: Failed to load models\n", encoding="utf-8")
            return Call(name=name, session_sent=prompt.session, session_reported=None, seconds=13.0,
                        exit_code=1, timed_out=False, usage=dict.fromkeys(copilot.USAGE_FIELDS, UNKNOWN))
        if name in self.ask_at:
            message = {"type": "assistant.message", "data": {"content": "1. ¿Se puede reservar dos veces?"}}
            (folder / f"{name}.events.jsonl").write_text(json.dumps(message) + "\n", encoding="utf-8")
        (lane / f"{name}.txt").write_text(prompt.text, encoding="utf-8")
        total = self.totals.get(prompt.session, 0) + 2
        self.totals[prompt.session] = total
        usage = {"requests": total // 2, "premium_requests": total, "nano_aiu": UNKNOWN}
        return Call(name=name, session_sent=prompt.session, session_reported=prompt.session, seconds=1.0,
                    exit_code=0, timed_out=False, usage=usage)


@pytest.fixture
def isolated(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    # Installing is pip's job: the install downloads nothing, and each sandbox gets no environment.
    monkeypatch.setattr(setup_command, "ensure_venv", lambda venv, requirements, wheels=None: None)
    monkeypatch.setattr(setup_command, "download_wheels",
                        lambda shop: (shop.wheels.mkdir(parents=True, exist_ok=True),
                                      (shop.wheels / "fastapi-0-py3-none-any.whl").write_bytes(b"")))
    monkeypatch.setattr(rounds, "ensure_venv", lambda venv, requirements, wheels=None: None)
    monkeypatch.setattr(run, "facilitator_passwords", lambda: {f"STEP_{n}": f"pw-{n}" for n in range(1, 8)})
    monkeypatch.setattr(run, "cli_version", lambda: "1.0.124")

    def fake_judge(shop, step, **options):
        assert options["copy"] is False, "the dry run must leave the clipboard alone"
        tests = [{"outcome": "passed"}, {"outcome": "failed", "open_rule": True}]
        record = {"step": step, "score_line": f"STEP {step} fake", "summary": "fake",
                  "lanes": {"a": {"tests": tests}, "b": {"tests": tests}}}
        with (shop.home / "results.jsonl").open("a", encoding="utf-8") as results:
            results.write(json.dumps(record) + "\n")
        return 0

    monkeypatch.setattr(run, "judge", fake_judge)
    return tmp_path


def _options(root: Path, steps: str, *, resume: bool = False, budget: float = 200) -> run.Options:
    return run.Options(steps=run.parse_steps(steps), name="t", resume=resume, budget=budget,
                       model=copilot.MODEL_ID, timeout_s=60, runs=root / "runs", lanes_root=root / "lanes")


def test_lane_a_keeps_one_session_and_lane_b_gets_a_new_one_per_step(isolated: Path) -> None:
    agent = FakeAgent()
    assert run.dry_run(_options(isolated, "1-2"), agent=agent) == 0

    record = load_json(isolated / "runs" / "t" / "run.json")
    lane_a = [prompt for name, prompt in agent.calls if name.startswith("a-")]
    assert [p.resume for p in lane_a] == [False, True]
    assert {p.session for p in lane_a} == {record["lane_a_session"]}
    assert all(p.autopilot for p in lane_a)

    lane_b = [(name, prompt) for name, prompt in agent.calls if name.startswith("b-")]
    assert [name for name, _ in lane_b] == ["b-01.questions", "b-01", "b-02.questions", "b-02"]
    assert [p.resume for _, p in lane_b] == [False, True, False, True]
    assert lane_b[1][1].text == GO_AHEAD and not any(p.autopilot for _, p in lane_b)
    assert lane_b[0][1].session == lane_b[1][1].session != lane_b[2][1].session

    for number in ("1", "2"):
        step = record["steps"][number]
        assert step["done"] and step["a"]["same_session"] and step["b"]["new_session"]
        assert step["judge"]["passed"] == {"a": 1, "b": 1} and step["judge"]["tests"] == 2
        assert step["judge"]["open_passed"] == {"a": 0, "b": 0} and step["judge"]["open_tests"] == 1
        for lane in ("a", "b"):
            diff = (isolated / "runs" / "t" / step[lane]["diff"]).read_text(encoding="utf-8")
            assert f"{lane}-0{number}" in diff
    # Lane A's usage is the session total minus what earlier steps spent; what the CLI did not say stays unknown.
    assert record["steps"]["2"]["a"]["usage"] == {"requests": 1, "premium_requests": 2, "nano_aiu": UNKNOWN}
    assert record["steps"]["2"]["b"]["usage"]["premium_requests"] == 4
    # Lane B's diff holds the agent's work, not the rung it was given.
    assert ".github/copilot-instructions.md" not in (isolated / "runs" / "t" / "b-01.diff").read_text(encoding="utf-8")


def test_lane_b_questions_are_answered_from_the_step_card(isolated: Path) -> None:
    agent = FakeAgent(ask_at=("b-02.questions",))
    assert run.dry_run(_options(isolated, "1-2"), agent=agent) == 0

    replies = {name: prompt.text for name, prompt in agent.calls if name in ("b-01", "b-02")}
    assert replies["b-01"] == GO_AHEAD, "a round with no question gets no card"
    assert replies["b-02"].startswith(run.step_text(2, "answer-card.es.md"))
    record = load_json(isolated / "runs" / "t" / "run.json")
    assert [record["steps"][n]["b"]["asked"] for n in ("1", "2")] == [False, True]


def test_a_call_lost_to_the_network_is_tried_once_more(isolated: Path) -> None:
    agent = FakeAgent(offline_at="a-01")
    assert run.dry_run(_options(isolated, "1"), agent=agent) == 0

    names = [name for name, _ in agent.calls if name.startswith("a-")]
    assert names == ["a-01", "a-01.retry"]
    step = load_json(isolated / "runs" / "t" / "run.json")["steps"]["1"]["a"]
    assert step["same_session"] and step["calls"][0]["exit_code"] == 0
    assert step["calls"][0]["retry_of"]["error"] == "Error: Failed to load models"


class RefusingAgent(FakeAgent):
    """The CLI rejects one call's command line, as it did a reply that began with a card line."""

    def __init__(self, refuse_at: str) -> None:
        super().__init__()
        self.refuse_at = refuse_at

    def __call__(self, prompt: Prompt, **kwargs) -> Call:
        if kwargs["name"] != self.refuse_at:
            return super().__call__(prompt, **kwargs)
        (kwargs["folder"] / f"{self.refuse_at}.stderr.txt").write_text("error: unexpected argument\n", encoding="utf-8")
        return Call(name=self.refuse_at, session_sent=prompt.session, session_reported=None, seconds=0.2,
                    exit_code=2, timed_out=False, usage=dict.fromkeys(copilot.USAGE_FIELDS, UNKNOWN))


def test_a_call_the_cli_refused_stops_the_run_instead_of_recording_nothing(isolated: Path) -> None:
    with pytest.raises(WorkshopError, match="refused b-01 before it started"):
        run.dry_run(_options(isolated, "1"), agent=RefusingAgent("b-01"))
    step = load_json(isolated / "runs" / "t" / "run.json")["steps"]["1"]
    assert "b" not in step and not step.get("done"), "the refused step stays to do, so a resume redoes it"


def test_a_failure_that_is_not_the_network_is_not_retried(tmp_path: Path) -> None:
    failed = Call(name="x", session_sent="s", session_reported="s", seconds=1, exit_code=1, timed_out=False)
    (tmp_path / "x.stderr.txt").write_text("Error: something else\n", encoding="utf-8")
    assert copilot.network_error(failed, tmp_path) is None
    (tmp_path / "x.stderr.txt").write_text("Copilot could not connect to the Copilot API\n", encoding="utf-8")
    assert copilot.network_error(failed, tmp_path) == "Copilot could not connect to the Copilot API"


def test_a_session_cut_short_by_the_sign_in_counts_as_the_network(tmp_path: Path) -> None:
    # The CLI exports the session and exits 1; the cause is only in the session's events.
    cut = Call(name="x", session_sent="s", session_reported="s", seconds=70, exit_code=1, timed_out=False)
    (tmp_path / "x.stderr.txt").write_text("Session exported to: x.md\n", encoding="utf-8")
    message = ("Execution failed: CAPI header preparation failed: GitHub credential authority error: "
               "GitHub CLI token lookup timed out after 5 seconds")
    events = [{"type": "assistant.turn_end", "data": {}}, {"type": "session.error", "data": {"message": message}}]
    (tmp_path / "x.events.jsonl").write_text("".join(json.dumps(event) + "\n" for event in events), encoding="utf-8")
    assert copilot.network_error(cut, tmp_path) == message


def test_a_killed_run_continues_without_redoing_finished_work(isolated: Path) -> None:
    with pytest.raises(Killed):
        run.dry_run(_options(isolated, "1-2"), agent=FakeAgent(kill_at="b-02"))
    record = load_json(isolated / "runs" / "t" / "run.json")
    assert record["steps"]["1"]["done"] and record["steps"]["2"]["a"]["done"]
    lane_b = Path(record["lanes"]) / "day1" / "B"
    assert (lane_b / "b-02.questions.txt").exists(), "the interrupted phase left its work behind"

    agent = FakeAgent()
    assert run.dry_run(_options(isolated, "1-2", resume=True), agent=agent) == 0
    assert [name for name, _ in agent.calls] == ["b-02.questions", "b-02"]
    record = load_json(isolated / "runs" / "t" / "run.json")
    assert record["steps"]["2"]["done"]
    assert git(lane_b, "status", "--porcelain").strip() == ""


def test_the_budget_guard_refuses_before_anything_runs(isolated: Path) -> None:
    agent = FakeAgent()
    assert run.estimate(7) == 7 * 2 * run.CALLS_PER_LANE_STEP * copilot.MULTIPLIER
    assert run.dry_run(_options(isolated, "1-3", budget=run.estimate(3) - 1), agent=agent) == 1
    assert agent.calls == [] and not (isolated / "runs").exists() and not (isolated / "lanes").exists()


def test_a_later_step_needs_the_ones_before_it(isolated: Path) -> None:
    with pytest.raises(WorkshopError, match="step 1 has not run"):
        run.dry_run(_options(isolated, "2-3"), agent=FakeAgent())


def test_steps_parse_as_a_range_within_day1() -> None:
    assert run.parse_steps("1-3") == [1, 2, 3]
    assert run.parse_steps("3") == [3]
    for wrong in ("0-2", "3-2", "1-4", "4", "x"):
        with pytest.raises(WorkshopError):
            run.parse_steps(wrong)


def test_the_command_line_matches_the_lane(tmp_path: Path) -> None:
    lane_a = copilot.command(Prompt("hola", "s-1", resume=True, autopilot=True), model="m",
                             share=tmp_path / "a.md", usage=tmp_path / "a.json")
    assert lane_a[:2] == ["copilot", "--prompt=hola"]
    assert {"--yolo", "--autopilot"} <= set(lane_a) and "--no-ask-user" not in lane_a
    assert lane_a[lane_a.index("--resume") + 1] == "s-1" and "--session-id" not in lane_a
    lane_b = copilot.command(Prompt("hola", "s-2", resume=False, autopilot=False), model="m",
                             share=tmp_path / "b.md", usage=tmp_path / "b.json")
    assert "--autopilot" not in lane_b and "--no-ask-user" in lane_b
    assert lane_b[lane_b.index("--session-id") + 1] == "s-2"


def test_a_reply_that_starts_with_a_card_line_is_still_the_prompt(tmp_path: Path) -> None:
    # The CLI takes a separate argument that starts with "-" for an unknown flag and exits before the call.
    reply = f"- Uno.\n\n{answers.BUILD}"
    args = copilot.command(Prompt(reply, "s-3", resume=True, autopilot=False), model="m",
                           share=tmp_path / "b.md", usage=tmp_path / "b.json")
    assert args[1] == f"--prompt={reply}" and reply not in args[2:]


def test_usage_the_cli_does_not_report_is_unknown_not_zero(tmp_path: Path) -> None:
    assert copilot.read_usage(tmp_path / "missing.json") == dict.fromkeys(copilot.USAGE_FIELDS, UNKNOWN)
    (tmp_path / "u.json").write_text(json.dumps({"totalPremiumRequestCost": 3, "totalUserRequests": 2}),
                                     encoding="utf-8")
    assert copilot.read_usage(tmp_path / "u.json") == {"requests": 2, "premium_requests": 3, "nano_aiu": UNKNOWN}
    assert run.delta({"premium_requests": 5, "requests": UNKNOWN}, {"premium_requests": 3}) == {
        "premium_requests": 2, "requests": UNKNOWN}


def test_the_session_id_comes_from_the_result_event(tmp_path: Path) -> None:
    events = tmp_path / "e.jsonl"
    events.write_text('not json\n{"type": "session.start"}\n{"type": "result", "sessionId": "abc"}\n',
                      encoding="utf-8")
    assert copilot.reported_session(events) == "abc"
    assert copilot.reported_session(tmp_path / "none.jsonl") is None


def test_records_refuse_a_code_folder() -> None:
    from src.workshop.dryrun.records import save_text
    from src.workshop.shop import CLONE_ROOT

    with pytest.raises(WorkshopError, match="code folder"):
        save_text(CLONE_ROOT / "src" / "workshop" / "x.txt", "no")


def _suite(root: Path, requests: int) -> factory.HiddenSuite:
    """A hidden suite on disk whose runner passes every file but lane A's from request 2 on."""
    (root / "source" / "judge").mkdir(parents=True)
    (root / "source" / "backlog").mkdir()
    for step in (1, 2, 3, 4):
        (root / "source" / "judge" / f"step_0{step}_x.py").write_text("", encoding="utf-8")
    for number in range(1, requests + 1):
        (root / "source" / "backlog" / f"backlog_{number:02d}_x.py").write_text("", encoding="utf-8")

    def runner(pack: dict[str, bytes], lane: Path, python: Path) -> list[Outcome]:
        broken = lane.name == "A" and "backlog_02_x.py" in pack
        return [Outcome(name=name, sentence="", outcome=FAILED if broken and name == "backlog_01_x.py" else PASSED)
                for name in sorted(pack)]

    return factory.HiddenSuite(root / "source", runner)


def _factory(root: Path, backlog: str, *, resume: bool = False, size_budget: int = factory.SIZE_BUDGET) -> run.Options:
    return run.Options(steps=run.parse_steps("1-3"), name="t", resume=resume, budget=1000, model=copilot.MODEL_ID,
                       timeout_s=60, runs=root / "runs", lanes_root=root / "lanes",
                       backlog=factory.parse_requests(backlog, 36), answers=answers.ASKED, size_budget=size_budget)


def test_the_factory_commits_one_request_at_a_time_from_day1s_end(isolated: Path) -> None:
    agent = FakeAgent(ask_at=("b-r02.questions",))
    backlog = factory.load_backlog()
    assert run.dry_run(_factory(isolated, "1-8"), agent=agent, suite=_suite(isolated, 8),
                       picker=lambda message, lines: [2]) == 0

    record = load_json(isolated / "runs" / "t" / "run.json")
    lanes = Path(record["lanes"]) / "day1"
    for lane in ("A", "B"):
        subjects = git(lanes / lane, "log", "--format=%s", "-8").splitlines()
        assert subjects == [backlog.get(n).title for n in range(8, 0, -1)], "one commit per request, titled"
        tagged = git(lanes / lane, "rev-list", "-n", "1", factory.DAY_30_TAG).strip()
        assert tagged == record["requests"][str(backlog.day_30_after)][lane.lower()]["commit"]
    # Lane A stays in its Day 1 session; lane B opens a new one per request, with its grill line first.
    lane_a = [prompt for name, prompt in agent.calls if name.startswith("a-")]
    assert {p.session for p in lane_a} == {record["lane_a_session"]} and all(p.resume for p in lane_a[1:])
    assert lane_a[3].text == backlog.prompt_a(1)
    questions = {name: prompt for name, prompt in agent.calls if name.startswith("b-r") and "questions" in name}
    assert len({p.session for p in questions.values()}) == 8
    assert questions["b-r08.questions"].text.startswith(factory.GRILL.format(number=8))
    assert backlog.text(8, "rung-lead.es.md") in questions["b-r08.questions"].text
    assert backlog.text(7, "change-request.es.md") in questions["b-r07.questions"].text
    # The rung goes in with the request's own commit.
    rung_commit = record["requests"]["8"]["b"]["commit"]
    assert "docs/state-machine.md" in git(lanes / "B", "show", "--name-only", "--format=", rung_commit)
    # Only the card line the picker chose is sent back.
    reply = next(prompt.text for name, prompt in agent.calls if name == "b-r02")
    card = answers.card_lines(backlog.text(2, "answer-card.es.md"))
    assert reply == f"{card[1]}\n\n{answers.BUILD}" and record["requests"]["2"]["b"]["card_lines_sent"] == [2]
    # The hidden suite grows by one file per request, and the record shows when a lane broke an old one.
    first, second = record["requests"]["1"]["suite"], record["requests"]["2"]["suite"]
    day1 = len(list(STEP0.glob("step_*.py"))) + 3
    assert first["a"] == {"passed": day1 + 1, "tests": day1 + 1, "failed": [],
                          "open_passed": 0, "open_tests": 0, "retired": []}, \
        "step 0, Day 1's packs, request 1"
    assert second["a"]["failed"] == ["backlog_01_x.py"] and second["b"]["passed"] == day1 + 2
    assert record["requests"]["1"]["shape"]["a"]["loc"] >= 0


def test_a_later_request_retires_a_test_only_while_its_rule_is_out(tmp_path: Path) -> None:
    suite = _suite(tmp_path, 4)
    backlog = tmp_path / "source" / "backlog"
    (backlog / "backlog_02_x.py").write_text('RETIRES = {"step_03_x.py::test_rate": 4}\n', encoding="utf-8")
    (backlog / "backlog_03_x.py").write_text('RETIRES = {"backlog_01_x.py::test_old": None}\n', encoding="utf-8")
    assert suite.retired(1) == set()
    assert suite.retired(3) == {"step_03_x.py::test_rate", "backlog_01_x.py::test_old"}
    assert suite.retired(4) == {"backlog_01_x.py::test_old"}, "a reversal brings the Day 1 test back"

    def runner(pack: dict[str, bytes], lane: Path, python: Path) -> list[Outcome]:
        return [Outcome(name="backlog_01_x.py::test_old", sentence="", outcome=FAILED),
                Outcome(name="backlog_01_x.py::test_new", sentence="", outcome=PASSED)]

    score = factory.HiddenSuite(suite.source, runner).score(3, tmp_path, tmp_path)
    assert score == {"passed": 1, "tests": 1, "failed": [], "open_passed": 0, "open_tests": 0,
                     "retired": sorted(suite.retired(3))}


def test_the_judge_collects_the_hidden_suites_files(tmp_path: Path) -> None:
    from src.workshop.judge.runner import run_tests

    pack = {"backlog_01_x.py": b"def test_collected():\n    pass\n", "step_00_x.py": b"def test_too():\n    pass\n"}
    outcomes = run_tests(pack, tmp_path, tmp_path, dead_reason="no app is needed here")
    assert {(outcome.name, outcome.outcome) for outcome in outcomes} == {
        ("backlog_01_x.py::test_collected", PASSED), ("step_00_x.py::test_too", PASSED)}


def test_the_factory_needs_the_hidden_suite_before_anything_runs(isolated: Path) -> None:
    agent = FakeAgent()
    code = run.dry_run(_factory(isolated, "1-3"), agent=agent, suite=_suite(isolated, 2))
    assert code == run.EXIT_NOT_CONFIRMED and agent.calls == []


def test_the_factory_stops_and_reports_past_the_size_budget(isolated: Path) -> None:
    code = run.dry_run(_factory(isolated, "1-3", size_budget=0), agent=FakeAgent(), suite=_suite(isolated, 3))
    record = load_json(isolated / "runs" / "t" / "run.json")
    assert code == 1 and "after request 1" in record["stopped"] and "2" not in record["requests"]


def test_a_killed_factory_continues_where_it_stopped(isolated: Path) -> None:
    suite = _suite(isolated, 2)
    with pytest.raises(Killed):
        run.dry_run(_factory(isolated, "1-2"), agent=FakeAgent(kill_at="b-r02.questions"), suite=suite)
    agent = FakeAgent()
    assert run.dry_run(_factory(isolated, "1-2", resume=True), agent=agent, suite=suite) == 0
    assert [name for name, _ in agent.calls] == ["b-r02.questions", "b-r02"]
    record = load_json(isolated / "runs" / "t" / "run.json")
    lane_b = Path(record["lanes"]) / "day1" / "B"
    assert git(lane_b, "log", "--format=%s", "-1").strip() == factory.load_backlog().get(2).title


def test_the_backlog_needs_day1s_end_state(isolated: Path) -> None:
    options = run.Options(steps=run.parse_steps("1-2"), name="t", resume=False, budget=1000, model=copilot.MODEL_ID,
                          timeout_s=60, runs=isolated / "runs", lanes_root=isolated / "lanes", backlog=[1])
    with pytest.raises(WorkshopError, match="Day 1's end state"):
        run.dry_run(options, agent=FakeAgent(), suite=_suite(isolated, 1))


def test_requests_parse_as_a_range_within_the_backlog() -> None:
    assert factory.parse_requests("1-10", 36) == list(range(1, 11))
    for wrong in ("0-2", "3-2", "1-37", "x"):
        with pytest.raises(WorkshopError):
            factory.parse_requests(wrong, 36)


def test_the_person_answers_only_what_was_asked() -> None:
    card = "# Tarjeta\n\n- Uno.\n- Dos,\n  sigue.\n- Tres.\n"
    assert answers.card_lines(card) == ["- Uno.", "- Dos,\n  sigue.", "- Tres."]
    asked = "¿Cuántos?"
    assert answers.answer(answers.ASKED, "Listo, construyo.", card, picker=_no_picker).text == GO_AHEAD
    assert answers.answer(answers.ASKED, asked, card, picker=lambda m, lines: [3, 1]).text == \
        f"- Uno.\n- Tres.\n\n{answers.BUILD}"
    assert answers.answer(answers.ASKED, asked, card, picker=lambda m, lines: []).text == answers.NOT_DECIDED
    whole = answers.answer(answers.CARD, asked, card, picker=_no_picker)
    assert whole.text.startswith(card.strip()) and whole.lines == [1, 2, 3]


def _no_picker(message: str, lines: list[str]) -> list[int]:
    raise AssertionError("the picker must not be asked")


# --- the Day 180 dry run: every step from the aged commit ---

def _open_aged(shop, day, **options) -> int:
    """Stands for `scripts\\open.bat day180`: two aged lanes, each with its commit tagged day-180."""
    from src.workshop.lanes import commit_all, init_repository

    for name in ("a", "b"):
        lane = shop.lane(name)
        lane.mkdir(parents=True)
        (lane / "app.py").write_text(f"AGED = {name!r}\n", encoding="utf-8")
        init_repository(lane)
        commit_all(lane, "request 36")
        git(lane, "tag", "day-180")
    return 0


def _fake_day180_judge(shop, step, **options):
    maintenance = {"step_tests": [1, 2], "regressions": [], "unconfirmed": [],
                   "places": {"expected": 2, "still_old": ["the due date"], "outside": [], "extra_files": []}}
    lane = {"tests": [{"outcome": "passed"}], "shape": {"loc": 10}, "maintenance": maintenance}
    record = {"step": step, "score_line": f"STEP {step} fake", "summary": "fake", "lanes": {"a": lane, "b": lane}}
    with (shop.home / "results.jsonl").open("a", encoding="utf-8") as results:
        results.write(json.dumps(record) + "\n")
    return 0


@pytest.mark.windows_only
def test_each_day180_step_starts_from_the_aged_commit_in_both_lanes(isolated: Path,
                                                                     monkeypatch: pytest.MonkeyPatch) -> None:
    from src.workshop.dryrun import day180

    monkeypatch.setattr(day180, "open_round", _open_aged)
    monkeypatch.setattr(day180, "facilitator_passwords",
                        lambda: {**{f"STEP_{n}": f"pw-{n}" for n in range(1, 8)}, "DAY180": "pw-round"})
    monkeypatch.setattr(run, "judge", _fake_day180_judge)
    seen: dict[str, list[str]] = {}
    beside: dict[str, list[str]] = {}

    class Watching(FakeAgent):
        def __call__(self, prompt: Prompt, *, name: str, lane: Path, **rest) -> Call:
            seen[name] = sorted(path.name for path in lane.iterdir() if path.suffix == ".txt")
            beside[name] = sorted(path.name for path in lane.parent.iterdir())
            return super().__call__(prompt, name=name, lane=lane, **rest)

    agent = Watching()
    options = run.Options(steps=day180.parse_day180_steps("4-5"), name="d", resume=False, budget=200,
                          model=copilot.MODEL_ID, timeout_s=60, runs=isolated / "runs", lanes_root=isolated / "lanes",
                          answers=answers.ASKED)

    assert day180.day180_run(options, agent=agent, picker=_no_picker) == 0

    record = load_json(isolated / "runs" / "d" / "run.json")
    # Step 5 sees nothing step 4 left: each lane was put back at the aged commit first.
    assert seen["a-05"] == [] and seen["b-05.questions"] == []
    # An agent that looks above its own folder finds no other lane there.
    assert beside["a-04"] == beside["a-05"] == ["A"] and beside["b-04"] == beside["b-05.questions"] == ["B"]
    assert sorted(path.name for path in (isolated / "lanes" / "d" / "day180").iterdir()) == ["A", "B"]
    for number in ("4", "5"):
        step = record["steps"][number]
        assert step["from_aged"] == {"a": True, "b": True}
        assert step["start"] == record["aged"]
        assert step["maintenance"]["a"]["places"]["still_old"] == ["the due date"]
    sessions = [prompt.session for name, prompt in agent.calls if name.startswith("a-")]
    assert len(set(sessions)) == 2 and all(prompt.autopilot for name, prompt in agent.calls if name.startswith("a-"))
    lane_b = [prompt for name, prompt in agent.calls if name.startswith("b-")]
    assert lane_b[0].session == lane_b[1].session != lane_b[2].session
    assert lane_b[0].text.startswith("Sigue prompts/grill.md")


def test_day180_steps_parse_within_day180() -> None:
    from src.workshop.dryrun import day180

    assert day180.parse_day180_steps(None) == [4, 5, 6, 7]
    assert day180.parse_day180_steps("6") == [6]
    with pytest.raises(WorkshopError, match="within Day 180"):
        day180.parse_day180_steps("3-5")
