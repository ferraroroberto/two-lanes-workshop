"""The rung map: every rung placed and paid, every Day 180 step briefed, and Day 1 silent about the later round."""
from __future__ import annotations

import re

from src.workshop.shop import CLONE_ROOT

RUNG_MAP = CLONE_ROOT / "docs" / "rung-map.md"
DAY1_STEPS = (1, 2, 3)
DAY180_STEPS = (4, 5, 6, 7)
RUNGS = range(1, 8)
COLUMNS = 4
DAY180_BRIEF = re.compile(r"^- \*\*Step (\d+), [^*]+\.\*\* (.+)$", re.M)
# Words that would tell a participant reading a Day 1 step what the later round is.
LATER_ROUND = re.compile(r"\b(?:day|d[ií]a)[ -]?180\b|\bday180\b", re.I)


def _section(title: str) -> str:
    text = RUNG_MAP.read_text(encoding="utf-8")
    start = text.index(f"\n## {title}\n")
    end = text.find("\n## ", start + 1)
    return text[start:end if end != -1 else None]


def _rows() -> dict[int, list[str]]:
    rows: dict[int, list[str]] = {}
    for line in _section("The map").splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0][:1].isdigit():
            rows[int(cells[0].split()[0])] = cells
    return rows


def test_every_rung_has_a_row_with_every_column_filled() -> None:
    rows = _rows()

    assert sorted(rows) == list(RUNGS)
    for rung, cells in rows.items():
        assert len(cells) == COLUMNS and all(cells), f"rung {rung}: {cells}"


def test_lane_b_meets_the_first_rungs_at_the_day1_step_of_the_same_number() -> None:
    rows = _rows()

    for step in DAY1_STEPS:
        assert rows[step][1] == f"Day 1, step {step}"
    assert all(rows[rung][1].startswith("Factory") for rung in RUNGS if rung not in DAY1_STEPS)


def test_every_day180_step_is_briefed_and_the_control_is_left_unnamed() -> None:
    """The map says a control exists; which step it is stays sealed (tests/unit/repo/test_no_spoilers.py)."""
    section = _section("Day 180 steps")
    briefs = {int(step): line for step, line in DAY180_BRIEF.findall(section)}

    assert sorted(briefs) == list(DAY180_STEPS)
    assert "a control" in _section("The map") or "a control" in RUNG_MAP.read_text(encoding="utf-8")
    assert not any("control" in line.lower() for line in briefs.values()), briefs


def test_the_layout_links_the_map() -> None:
    assert "(rung-map.md)" in (CLONE_ROOT / "docs" / "layout.md").read_text(encoding="utf-8")


def test_no_day1_step_text_names_the_later_round() -> None:
    named = [path.relative_to(CLONE_ROOT).as_posix()
             for step in DAY1_STEPS
             for path in sorted((CLONE_ROOT / "data" / "steps" / f"{step:02d}").rglob("*"))
             if path.is_file() and LATER_ROUND.search(path.read_text(encoding="utf-8"))]
    assert named == []
