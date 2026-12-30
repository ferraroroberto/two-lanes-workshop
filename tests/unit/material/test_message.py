"""The workshop's message: its numbers match the record, and its limits stand wherever it is claimed."""
from __future__ import annotations

import re

import pytest

from src.workshop.shop import CLONE_ROOT

RECORD = "docs/dry-run.md"
#: Every page that quotes the recorded result, with how many times it tells it (one per language).
CLAIMS = {"README.md": 1, "docs/facilitator-guide.md": 1, "docs/prework.md": 2, "data/deck/slides.json": 2}
CAUGHT_B, CAUGHT_A = r"42, 39 (?:and|y) 40", r"30, 29 (?:and|y) 32"
#: What has to be said with the result: the runs, request 54's lean, and that aging was not shown.
LIMITS = {
    "three runs": r"three (?:recorded )?runs|tres ejecuciones",
    "request 54": r"request \(54\)|petición \(la 54\)",
    "aging not shown": r"no difference was shown|do not show that messy code|no demuestran que el código desordenado"
                       r"|messy code ages worse did not show|código desordenado envejezca peor no se vio",
}


def _text(name: str) -> str:
    return (CLONE_ROOT / name).read_text(encoding="utf-8")


def test_the_quoted_numbers_are_the_recorded_ones() -> None:
    section = _text(RECORD).split("## What asking caught, and what it cost\n")[1].split("\n## ")[0]
    caught = re.findall(r"^\| g\d \| (\d+)/57 \| (\d+)/57 \|", section, re.MULTILINE)
    spent = re.findall(r"^\| g\d \| (\d+) / (\d+) \| (\d+) / (\d+) \|", section, re.MULTILINE)

    assert caught == [("30", "42"), ("29", "39"), ("32", "40")]
    assert [row[:2] for row in spent] == [("75", "150")] * 3
    minutes_a, minutes_b = ([int(row[lane]) for row in spent] for lane in (2, 3))
    assert (min(minutes_a), max(minutes_a), min(minutes_b), max(minutes_b)) == (76, 100, 158, 180)


@pytest.mark.parametrize("name", CLAIMS)
def test_the_limits_stand_wherever_the_result_is_claimed(name: str) -> None:
    text = _text(name)
    for figure in (CAUGHT_B, CAUGHT_A, r"\b150\b", r"\b158\b"):
        assert len(re.findall(figure, text)) >= CLAIMS[name], f"{name}: {figure}"
    missing = [limit for limit, words in LIMITS.items()
               if len(re.findall(words, text, re.IGNORECASE)) < CLAIMS[name]]
    assert missing == []
