"""The judge's parts on their own: the score line grammar, the page check, metrics, clipboard, answers."""
from __future__ import annotations

import logging
import random
import re
import subprocess
import sys
from pathlib import Path
from typing import Optional

import pytest

from src.workshop.judge import command
from src.workshop.judge.metrics import measure
from src.workshop.judge.model import (
    FAILED,
    NOT_RUN,
    PASSED,
    LaneScore,
    Outcome,
    PageCheck,
    Shape,
)
from src.workshop.judge.packs import parse_step
from src.workshop.judge.page_check import check_page
from src.workshop.judge.summary import (
    numbers,
    page_part,
    rules_sentence,
    score_line,
    summary,
)
from src.workshop.lane_app import Reply
from src.workshop.lanes import commit_all, init_repository
from src.workshop.shop import CLONE_ROOT, WorkshopError

TOOLS = [{"id": 1, "name": "cordless drill", "status": "on_loan"}, {"id": 2, "name": "ladder 3 m", "status": "available"}]


def _grammar() -> re.Pattern[str]:
    text = (CLONE_ROOT / "docs" / "score-line.md").read_text(encoding="utf-8")
    block = re.search(r"```regex\n(.*?)\n```", text, re.DOTALL)
    assert block, "docs/score-line.md has no regex block"
    return re.compile(block[1], re.VERBOSE)


def _lane(rng: random.Random, name: str) -> LaneScore:
    total = rng.randint(1, 45)
    passed = rng.randint(0, total)
    started = rng.random() > 0.2
    outcomes = [PASSED] * passed + [FAILED if started else NOT_RUN] * (total - passed)
    names = [f"tool {n}" for n in range(rng.randint(0, 4))]
    page = rng.choice([None, PageCheck(12), PageCheck(12, disagree=names), PageCheck(12, unknown=names)])
    spellings = {"on_loan": ["on_loan", "borrowed", "out"][: rng.randint(1, 3)]} if rng.random() > 0.3 else {}
    return LaneScore(name=name, started=started, start_error="" if started else "boom",
                     tests=[Outcome(f"t{n}", "a test", outcome) for n, outcome in enumerate(outcomes)],
                     page=page if started else None, shape=Shape(loc=rng.randint(0, 25_000), files=3, largest=None),
                     spellings=spellings)


def test_twenty_generated_score_lines_parse_with_the_documented_grammar() -> None:
    grammar, rng = _grammar(), random.Random(20)
    for _ in range(20):
        lanes = [_lane(rng, "a"), _lane(rng, "b")]
        line = score_line(rng.choice(["0", "1", "4", "7", "final"]), lanes)
        parsed = grammar.fullmatch(line)
        assert parsed, line
        for lane in lanes:
            assert int(parsed[f"passed_{lane.name}"]) == lane.count(PASSED), line
            assert int(parsed[f"total_{lane.name}"]) == len(lane.tests), line


def test_the_documented_example_parses() -> None:
    printed = "STEP 4  A 9/22 · page 3✗ · 1,180 loc · 6 statuses\n        B 22/22 · page ✓ · 540 loc · 1 status"
    assert _grammar().fullmatch(printed)


class FakeApp:
    def __init__(self, page: str) -> None:
        self.page = page

    def request(self, method: str, path: str, body: Optional[dict] = None) -> Reply:
        if path == "/":
            return Reply(200, self.page)
        if path == "/api/tools":
            return Reply(200, '[{"id": 1, "name": "cordless drill"}, {"id": 2, "name": "ladder 3 m"}]')
        if path.startswith("/api/tools/"):
            tool = TOOLS[int(path.rsplit("/", 1)[1]) - 1]
            return Reply(200, '{"status": "%s"}' % tool["status"])
        return Reply(404, "{}")


def test_a_tool_missing_from_the_page_is_unknown_never_a_match() -> None:
    page = "<table><tr><td>cordless drill</td><td>Borrowed</td></tr></table>"
    check = check_page(FakeApp(page), 2)
    assert check == PageCheck(checked=2, disagree=[], unknown=["ladder 3 m"])
    lane = LaneScore("a", True, "", [], check, Shape(0, 0, None), {})
    assert page_part(lane) == "page unknown"


def test_a_disagreement_outranks_an_unknown_in_the_score_line() -> None:
    page = "<table><tr><td>cordless drill</td><td>available</td></tr><tr><td>ladder 3 m</td><td>?</td></tr></table>"
    check = check_page(FakeApp(page), 1)
    assert check is not None and check.disagree == ["cordless drill"] and check.unknown == ["ladder 3 m"]
    assert page_part(LaneScore("a", True, "", [], check, Shape(0, 0, None), {})) == "page 1✗"


def _scored(name: str, *outcomes: tuple[str, bool]) -> LaneScore:
    tests = [Outcome(f"t{n}", "a rule", outcome, open_rule=open_rule) for n, (outcome, open_rule) in enumerate(outcomes)]
    return LaneScore(name, True, "", tests, PageCheck(0), Shape(0, 0, None), {})


def test_the_summary_splits_stated_rules_from_rules_left_to_a_question() -> None:
    guessed = _scored("a", (PASSED, False), (PASSED, False), (FAILED, True), (PASSED, True))
    asked = _scored("b", (PASSED, False), (PASSED, False), (PASSED, True), (PASSED, True))
    assert rules_sentence([guessed, asked]) == ("Rules the request states: A 2/2, B 2/2. "
                                                "Rules it leaves to a question: A 1/2, B 2/2.")
    assert summary([guessed, asked]).startswith("Rules the request states:")
    assert "  rules        2/2 stated, 1/2 left to a question" in numbers(guessed)


def test_a_pack_with_no_open_rule_has_no_rules_sentence() -> None:
    lanes = [_scored("a", (PASSED, False)), _scored("b", (FAILED, False))]
    assert rules_sentence(lanes) == ""
    assert summary(lanes).startswith("Lane A:")
    assert not any(line.startswith("  rules") for line in numbers(lanes[0]))


def test_metrics_leave_out_tests_and_ignored_files(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    lane = tmp_path / "lane"
    files = {
        "app/main.py": 'A = "available"\nB = "Borrowed"\nC = "on loan"\n',
        "app/templates/index.html": "{% if s == 'out' %}x{% endif %}\n",
        "tests/test_app.py": 'X = "loaned"\n' * 50,
        "build/generated.py": "Y = 1\n" * 500,
        ".gitignore": "build/\n",
    }
    for name, text in files.items():
        (lane / name).parent.mkdir(parents=True, exist_ok=True)
        (lane / name).write_text(text, encoding="utf-8")
    init_repository(lane)
    commit_all(lane, "lane")
    (lane / "app" / "new.py").write_text("def f():\n" + "    pass\n" * 60, encoding="utf-8")  # new, not committed
    shape, spellings = measure(lane)
    assert (shape.loc, shape.files, shape.largest) == (65, 3, ("app/new.py", 61))
    assert shape.long_functions == ["app/new.py:f (61 lines)"]
    assert spellings == {"available": ["available"], "on_loan": ["on_loan", "borrowed", "out"]}


def test_a_failed_clipboard_copy_is_logged_and_does_not_stop(monkeypatch: pytest.MonkeyPatch,
                                                            caplog: pytest.LogCaptureFixture) -> None:
    def broken(*args, **kwargs) -> subprocess.CompletedProcess:
        raise OSError("no clipboard here")

    monkeypatch.setattr(command.subprocess, "run", broken)
    monkeypatch.setattr(command.sys, "platform", "win32")
    caplog.set_level(logging.WARNING, logger="workshop")
    assert command.copy_to_clipboard("STEP 1  A 1/1") is False
    assert "not copied (no clipboard here)" in caplog.text


@pytest.mark.skipif(sys.platform != "win32", reason="the clipboard copy is for Windows")
def test_the_clipboard_copy_keeps_every_symbol_on_windows() -> None:
    line = "STEP 4  A 9/22 · page 3✗ · 1,180 loc · 6 statuses\n        B 22/22 · page ✓ · 540 loc · 1 status"
    assert command.copy_to_clipboard(line)
    shell = "C:/Windows/System32/WindowsPowerShell/v1.0/powershell.exe"
    read = subprocess.run([shell, "-NoProfile", "-Command",
                           "[Console]::OutputEncoding=[Text.Encoding]::UTF8; Get-Clipboard -Raw"],
                          capture_output=True, timeout=60, creationflags=subprocess.CREATE_NO_WINDOW, check=True)
    assert read.stdout.decode("utf-8").rstrip("\r\n") == line.replace("\n", "\r\n")


@pytest.mark.parametrize(("answer", "counts"), [("7 2", {"a": 7, "b": 2}), ("A: 12, B: 3", {"a": 12, "b": 3}),
                                                ("seis", None), ("5", None), (None, None)])
def test_the_prompt_answer_is_read_as_two_numbers(answer: Optional[str], counts: Optional[dict]) -> None:
    assert command.read_prompt_count(answer) == counts


def test_steps_are_0_to_7_or_final() -> None:
    assert [parse_step(text) for text in ("0", " 07 ", "FINAL")] == ["0", "7", "final"]
    for bad in ("8", "-1", "two", ""):
        with pytest.raises(WorkshopError):
            parse_step(bad)
