"""The aging factory's backlog: its size, its texts in both languages, and the rung schedule the map sets."""
from __future__ import annotations

import re
from collections import Counter

import pytest

from src.workshop.dryrun.factory import BACKLOG, load_backlog
from src.workshop.shop import CLONE_ROOT

KINDS = ("feature", "rule-change", "field-bug", "rename", "reversal")
FILES = ("change-request.es.md", "change-request.en.md", "answer-card.es.md", "answer-card.en.md")
FACTORY_RUNGS = (4, 5, 6, 7)
#: How far a rung may sit from the request the map names with "about".
ABOUT = 2
TITLE_MAX = 60
#: Requests in half a year; the pre-registration (docs/aging.md) fixes the second half's mix to the first's.
HALF = 36
ENDPOINT = re.compile(r"`(GET|POST|PUT|PATCH|DELETE) (/[^`?]*)")
ABOUT_REQUEST = re.compile(r"about request (\d+)")
# What the Day 180 steps change (docs/rung-map.md): a backlog request must not get there first.
DAY180_CHANGES = re.compile(r"\blost\b|\bperdid[ao]s?\b|\bexport|\bexporta|\bday[ -]?180\b|\bd[ií]a[ -]?180\b", re.I)
BACKLOG_REQUESTS = load_backlog().requests


def _map_rows() -> dict[int, str]:
    text = (CLONE_ROOT / "docs" / "rung-map.md").read_text(encoding="utf-8")
    rows = {}
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if line.startswith("|") and cells[0][:1].isdigit():
            rows[int(cells[0].split()[0])] = cells[1]
    return rows


def _first(kind: str) -> int:
    return next(request.number for request in BACKLOG_REQUESTS if request.kind == kind)


def test_the_backlog_stands_for_a_year_in_two_halves_of_the_same_mix() -> None:
    backlog = load_backlog()
    halves = [Counter(request.kind for request in backlog.requests[start:start + HALF]) for start in (0, HALF)]

    assert len(backlog.requests) == 2 * HALF
    assert halves[0] == halves[1], "the second half-year asks for the same kinds of change as the first"
    assert sorted(path.name for path in BACKLOG.iterdir() if path.is_dir()) == [
        f"{n:02d}" for n in range(1, len(backlog.requests) + 1)]
    assert {request.kind for request in backlog.requests} == set(KINDS), "features, rule changes, bugs, renames, reversals"
    assert 1 <= backlog.day_30_after < len(backlog.requests)


@pytest.mark.parametrize("request_", BACKLOG_REQUESTS, ids=lambda r: f"{r.number:02d}")
def test_every_request_has_its_texts_in_both_languages(request_) -> None:
    folder = BACKLOG / f"{request_.number:02d}"
    texts = {name: (folder / name).read_text(encoding="utf-8") for name in FILES}

    assert len(request_.title) <= TITLE_MAX, "the title is the commit subject"
    assert ENDPOINT.findall(texts["change-request.es.md"]) == ENDPOINT.findall(texts["change-request.en.md"])
    cards = [texts[name].count("\n- ") for name in ("answer-card.es.md", "answer-card.en.md")]
    assert cards[0] == cards[1] > 0, "both cards carry the same answers"
    assert (folder / "rung-lead.es.md").is_file() == (request_.rung is not None)
    for name, text in texts.items():
        assert not DAY180_CHANGES.search(text), f"{name} gets to a Day 180 change first"


def test_lane_b_climbs_rungs_4_to_7_where_the_map_places_them() -> None:
    rows = _map_rows()
    placed = {request.rung: request.number for request in BACKLOG_REQUESTS if request.rung is not None}

    assert sorted(placed) == list(FACTORY_RUNGS)
    # Each rung's instructions build on the one before, so they arrive in order.
    assert [placed[rung] for rung in FACTORY_RUNGS] == sorted(placed.values())
    for rung in FACTORY_RUNGS:
        about = ABOUT_REQUEST.search(rows[rung])
        if about:
            assert abs(placed[rung] - int(about.group(1))) <= ABOUT, f"rung {rung}: {rows[rung]}"
    assert "first rule change" in rows[6] and placed[6] == _first("rule-change")
    assert "first field bug" in rows[7] and placed[7] == _first("field-bug")
