"""The Day 180 judge end to end: two aged fixture lanes, a sealed fixture pack with a places record.

Lane A changes two of the four places that hold the loan period, copies the old rule into a new
file and breaks the member list; lane B changes all four and breaks nothing. The old-period test
is replaced by the step's own rule, so it is never counted as a regression.
"""
from __future__ import annotations

import json
import logging
import shutil
from pathlib import Path

import pytest
import pyzipper

from src.workshop.judge import command
from src.workshop.lanes import commit_all, git, init_repository
from src.workshop.rounds import AGED_TAG
from src.workshop.shop import CLONE_ROOT, Workshop

FIXTURES = Path(__file__).parent / "fixtures" / "judge"
PASSWORD = "fixture-step-four"
OLD, NEW = "timedelta(days=7)", "timedelta(days=14)"


@pytest.fixture
def shop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setattr(command, "copy_to_clipboard", lambda text: True)
    return Workshop(clone=tmp_path / "clone", home=tmp_path / "two-lanes", keep=tmp_path / "keep").for_step("4")


def _aged_lane(shop: Workshop, name: str, *, tag: bool = True) -> Path:
    """The aged app, committed and tagged as the Day 180 sandbox opens."""
    lane = shop.lane(name)
    shutil.copytree(CLONE_ROOT / "data" / "starter", lane, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    shutil.copytree(FIXTURES / "aged", lane, dirs_exist_ok=True)
    init_repository(lane)
    commit_all(lane, "aged")
    if tag:
        git(lane, "tag", AGED_TAG)
    return lane


def _seal_pack(shop: Workshop, *, places: bool = True) -> None:
    (shop.clone / "data" / "vault").mkdir(parents=True)
    with pyzipper.AESZipFile(shop.clone / "data" / "vault" / "judge-04.zip", "w", encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(PASSWORD.encode())
        for path in sorted((FIXTURES / "day180").iterdir()):
            if places or path.name != "places.json":
                archive.writestr(f"pack/{path.name}", path.read_bytes())


def _lane_a_half_done(lane: Path) -> None:
    main = lane / "app" / "main.py"
    text = main.read_text(encoding="utf-8").replace(OLD, NEW, 2)
    text = text.replace("    return MEMBERS\n", "    return MEMBERS[:1]\n")
    main.write_text(text, encoding="utf-8")
    # A copy of an old helper beside the one it should have changed.
    (lane / "app" / "periods.py").write_text("from datetime import date, timedelta\n\n\n"
                                             "def overdue_from(start: date) -> date:\n"
                                             f"    return start + {OLD}\n", encoding="utf-8")


def _lane_b_done(lane: Path) -> None:
    main = lane / "app" / "main.py"
    main.write_text(main.read_text(encoding="utf-8").replace(OLD, NEW), encoding="utf-8")
    (lane / "docs").mkdir(exist_ok=True)
    (lane / "docs" / "spec-loan-period.md").write_text("# Loan period\n\n14 days.\n", encoding="utf-8")
    (lane / "tests" / "test_period.py").write_text("def test_period():\n    assert 14 == 14\n", encoding="utf-8")


def _judged(shop: Workshop, caplog: pytest.LogCaptureFixture) -> str:
    caplog.set_level(logging.INFO, logger="workshop")
    assert command.judge(shop, "4", ask=lambda prompt: PASSWORD, answer=lambda: "3 5") == 0
    return "\n".join(record.getMessage() for record in caplog.records)


def test_a_half_done_lane_that_broke_one_old_behaviour(shop: Workshop, caplog: pytest.LogCaptureFixture) -> None:
    _lane_a_half_done(_aged_lane(shop, "a"))
    _lane_b_done(_aged_lane(shop, "b"))
    _seal_pack(shop)

    out = _judged(shop, caplog)

    # 3 step 0 tests, 2 hidden-suite tests and 4 of the step's own: 9 in all. The hidden-suite test the
    # step's rule replaces is out of force, so a lane that made the change is not scored down for it.
    assert "STEP 4  A 6/9 · page ✓ · " in out and "        B 9/9 · page ✓ · " in out
    assert "test_loan_is_seven_days" not in out
    assert ("The step's own checks: 2/4. Places: 2 of 4 changed, 2 still hold the old rule "
            "(the overdue report, the reminder). The old rule also shows outside the recorded places, "
            "in app/periods.py (1) (a heuristic). 1 more app file was touched beyond them. "
            "1 old behaviour broke: The member list.") in out
    assert ("The step's own checks: 4/4. Places: 4 of 4 changed. 0 more app files were touched beyond them. "
            "No old behaviour broke.") in out
    assert "the room answers it on the phones, as self-reported" in out
    for expected in ("  step tests   2/4", "  places       2 of 4 changed, 2 still hold the old rule",
                     "    old        the overdue report", "    old        the reminder",
                     "    outside    app/periods.py (1) (a heuristic)", "  extra files  1",
                     "    extra      app/periods.py", "  regressions  1",
                     "    broke      backlog_01_members.py::test_list_members: The member list",
                     "  step tests   4/4", "  places       4 of 4 changed, 0 still hold the old rule",
                     "  extra files  0", "  regressions  0", "  said unsure  unknown: self-reported on the phones"):
        assert expected in out, expected
    record = json.loads((shop.home / "results.jsonl").read_text(encoding="utf-8").splitlines()[-1])
    kept = record["lanes"]["a"]["maintenance"]
    assert kept["places"]["expected"] == 4 and kept["said_unsure"] == "unknown"
    assert [test["name"] for test in kept["regressions"]] == ["backlog_01_members.py::test_list_members"]


def test_without_a_places_record_the_checks_are_not_confirmed(shop: Workshop,
                                                              caplog: pytest.LogCaptureFixture) -> None:
    _lane_a_half_done(_aged_lane(shop, "a"))
    _lane_b_done(_aged_lane(shop, "b", tag=False))
    _seal_pack(shop, places=False)

    out = _judged(shop, caplog)

    assert out.count("Places and regressions are not confirmed: the judge pack holds no places record") == 2
    assert "  regressions  not confirmed: no places record for this lane" in out
    assert "No old behaviour broke." not in out


def test_an_untagged_lane_has_its_extra_files_unknown(shop: Workshop, caplog: pytest.LogCaptureFixture) -> None:
    _lane_a_half_done(_aged_lane(shop, "a"))
    _lane_b_done(_aged_lane(shop, "b", tag=False))
    _seal_pack(shop)

    out = _judged(shop, caplog)

    assert "The files touched beyond the places are unknown: the lane has no aged commit to compare with." in out
    assert "  extra files  unknown (no aged commit)" in out
