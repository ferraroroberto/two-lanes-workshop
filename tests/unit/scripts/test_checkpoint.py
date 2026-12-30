"""An aging checkpoint: which run it takes, and a vault of its own that the Day 180 dry run reads."""
from __future__ import annotations

import json
from pathlib import Path

import pytest

from scripts import checkpoint
from src.workshop.dryrun import day180
from src.workshop.shop import WorkshopError


def _runs(folder: Path, scores: dict[str, int]) -> Path:
    for name, score in scores.items():
        (folder / name).mkdir(parents=True)
        entry = {"done": True, "suite": {"a": {"passed": score}, "b": {"passed": 0}}}
        (folder / name / "run.json").write_text(json.dumps({"requests": {"54": entry}}), encoding="utf-8")
    return folder


def test_the_run_with_the_median_lane_a_score_is_chosen_and_the_earlier_on_a_tie(tmp_path: Path) -> None:
    runs = _runs(tmp_path, {"g1": 150, "g2": 140, "g3": 145})

    assert checkpoint.median_run(checkpoint.lane_a_scores(["g1", "g2", "g3"], 54, runs)) == "g3"
    assert checkpoint.median_run({"g1": 140, "g2": 150, "g3": 140}) == "g1"
    with pytest.raises(WorkshopError, match="has not finished request 72"):
        checkpoint.lane_a_scores(["g1"], 72, runs)
    with pytest.raises(WorkshopError, match="odd number"):
        checkpoint.median_run({"g1": 1, "g2": 2})


def _source(old: str) -> dict[str, bytes]:
    record = {"replaced": [], "lanes": {"a": {"places": [{"what": "the period", "file": "app/main.py", "old": old}]}}}
    files = {f"day180/places-{step:02d}.json": json.dumps(record).encode() for step in range(4, 8)}
    return {**files, "day180/A/app/main.py": b"DAYS = 7\n"}


def test_a_place_that_is_not_in_the_aged_app_is_named() -> None:
    assert checkpoint.unmatched_places(_source("DAYS = 7")) == []
    assert checkpoint.unmatched_places(_source("DAYS = 9"))[0] == "step 4, lane A: the period (app/main.py)"


def test_a_day_180_run_refuses_a_checkpoint_that_is_not_sealed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(day180, "CHECKPOINTS", tmp_path)

    assert day180.checkpoint_folder(None) is None
    with pytest.raises(WorkshopError, match="no sealed checkpoint"):
        day180.checkpoint_folder(54)
    (tmp_path / "54" / "data" / "vault").mkdir(parents=True)
    (tmp_path / "54" / "data" / "vault" / "day180.zip").write_bytes(b"")
    assert day180.checkpoint_folder(54) == tmp_path / "54"
