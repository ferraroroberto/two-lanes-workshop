"""Freezing a factory run's aged apps as the Day 180 round, with a stand-in for the hidden suite."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts import freeze_day180
from src.workshop.dryrun.factory import HiddenSuite
from src.workshop.judge.model import FAILED, PASSED, Outcome
from src.workshop.lanes import commit_all, git, init_repository
from src.workshop.shop import WorkshopError


def _outcome(name: str, outcome: str) -> Outcome:
    return Outcome(name=name, sentence=name, outcome=outcome)


def _suite(source: Path) -> HiddenSuite:
    (source / "backlog").mkdir(parents=True, exist_ok=True)
    (source / "backlog" / "backlog_01_a.py").write_text("def test_old(api):\n    pass\n", encoding="utf-8")
    (source / "backlog" / "backlog_02_b.py").write_text(
        'RETIRES = {"backlog_01_a.py::test_old": None}\n', encoding="utf-8")

    def runner(pack: dict[str, bytes], lane: Path, python: Path) -> list[Outcome]:
        lost = (lane / "app.py").read_text(encoding="utf-8").startswith("A")
        return [_outcome("backlog_01_a.py::test_old", PASSED), _outcome("backlog_02_b.py::test_new", PASSED),
                _outcome("backlog_02_b.py::test_rule", FAILED if lost else PASSED)]

    return HiddenSuite(source, runner=runner)


@pytest.fixture
def factory_run(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    lanes = tmp_path / "lanes" / "f9"
    for name in ("A", "B"):
        lane = lanes / "day1" / name
        (lane / ".venv").mkdir(parents=True)
        (lane / "app.py").write_text(f"{name} = 1\n", encoding="utf-8")
        init_repository(lane)
        commit_all(lane, "request 2")
    record = {"run": "f9", "lanes": str(lanes), "requests": {"1": {"done": True}, "2": {"done": True}}}
    (tmp_path / "runs" / "f9").mkdir(parents=True)
    (tmp_path / "runs" / "f9" / "run.json").write_text(json.dumps(record), encoding="utf-8")
    return tmp_path


def test_a_frozen_round_keeps_history_tags_the_aged_commit_and_records_what_passes(factory_run: Path) -> None:
    source = factory_run / "source"

    assert freeze_day180.freeze("f9", source, runs=factory_run / "runs", suite=_suite(source)) == 0

    frozen = json.loads((source / "day180" / "freeze.json").read_text(encoding="utf-8"))
    assert frozen["run"] == "f9" and frozen["request"] == 2
    # The retired test is out of force, and lane A's failing test is not kept as passing.
    assert frozen["passing"] == {"a": ["backlog_02_b.py::test_new"],
                                 "b": ["backlog_02_b.py::test_new", "backlog_02_b.py::test_rule"]}
    for name in ("a", "b"):
        lane = source / "day180" / name.upper()
        assert git(lane, "rev-parse", "day-180^{commit}").strip() == frozen["commits"][name]
        assert not (lane / ".venv").exists()


def test_freezing_refuses_a_second_round_or_a_lane_with_uncommitted_work(factory_run: Path) -> None:
    source = factory_run / "source"
    (factory_run / "lanes" / "f9" / "day1" / "B" / "app.py").write_text("changed\n", encoding="utf-8")
    with pytest.raises(WorkshopError, match="uncommitted changes"):
        freeze_day180.freeze("f9", source, runs=factory_run / "runs", suite=_suite(source))
    # Refused before anything is copied: no half-frozen round is left behind.
    assert not (source / "day180").exists()

    (source / "day180" / "A").mkdir(parents=True, exist_ok=True)
    with pytest.raises(WorkshopError, match="already holds a frozen round"):
        freeze_day180.freeze("f9", source, runs=factory_run / "runs", suite=_suite(source))


def test_a_checkpoint_holds_the_lane_as_it_stood_and_nothing_later(factory_run: Path) -> None:
    lanes = factory_run / "lanes" / "f9" / "day1"
    path = factory_run / "runs" / "f9" / "run.json"
    record = json.loads(path.read_text(encoding="utf-8"))
    record["requests"]["1"] = {"done": True, **{
        name: {"commit": git(lanes / name.upper(), "rev-parse", "HEAD").strip()} for name in ("a", "b")}}
    path.write_text(json.dumps(record), encoding="utf-8")
    for name in ("A", "B"):
        (lanes / name / "later.py").write_text("LATER = 1\n", encoding="utf-8")
        commit_all(lanes / name, "a later request")
    source, target = factory_run / "source", factory_run / "checkpoint"

    assert freeze_day180.freeze("f9", source, runs=factory_run / "runs", suite=_suite(source),
                                at_request=1, target=target) == 0

    assert json.loads((target / "freeze.json").read_text(encoding="utf-8"))["request"] == 1
    assert not (source / "day180").exists()
    for name in ("A", "B"):
        assert not (target / name / "later.py").exists()
        assert "a later request" not in git(target / name, "log", "--all", "--reflog", "--format=%s")
        # Not even as a loose commit an agent could dig up.
        assert "commit" not in git(target / name, "fsck", "--lost-found", "--no-reflogs")


def test_a_run_with_a_gap_in_its_requests_is_not_frozen() -> None:
    with pytest.raises(WorkshopError, match="unbroken"):
        freeze_day180.last_request({"run": "f9", "requests": {"1": {"done": True}, "3": {"done": True}}})
