"""Day 180's maintenance checks: the places a change should reach, and the old behaviours it kept.

The places record, `places.json` in a Day 180 step's judge pack, is written when the aged sandboxes
are frozen. For each lane it lists every place the step's concept lives, as a file and a pattern
that matches the old rule there, and the hidden-suite tests that passed at the freeze. The lane is
only read, never changed (docs/judge.md).
"""
from __future__ import annotations

import json
import re
from collections import Counter
from pathlib import Path, PurePosixPath
from typing import Any, Optional

from src.workshop.judge.metrics import counted_files, is_app_code
from src.workshop.judge.model import (
    FAILED,
    NOT_RUN,
    PASSED,
    Maintenance,
    Outcome,
    Places,
)
from src.workshop.judge.packs import PLACES_FILE
from src.workshop.rounds import AGED_TAG
from src.workshop.shop import WorkshopError, run

#: The record's lists of hidden-suite tests not in force: retired by the backlog, replaced by the step.
OUT_OF_FORCE = ("retired", "replaced")


def _is_place(place: Any) -> bool:
    if not isinstance(place, dict) or not all(isinstance(place.get(key), str) for key in ("what", "file", "old")):
        return False
    try:
        re.compile(place["old"])
    except re.error:
        return False
    return True


def _is_lane(lane: Any) -> bool:
    return (isinstance(lane, dict) and isinstance(lane.get("places"), list) and isinstance(lane.get("passing"), list)
            and all(_is_place(place) for place in lane["places"]))


def read_record(data: Optional[bytes]) -> Optional[dict]:
    """The places record, or None when the pack holds none; a record of the wrong shape stops the judge."""
    if data is None:
        return None
    try:
        record = json.loads(data.decode("utf-8"))
    except ValueError as exc:
        raise WorkshopError(f"{PLACES_FILE} in the judge pack is not JSON ({exc}). Try `git pull`.") from exc
    lanes = record.get("lanes") if isinstance(record, dict) else None
    if not isinstance(lanes, dict) or not all(_is_lane(lane) for lane in lanes.values()) \
            or not all(isinstance(record.get(key, []), list) for key in OUT_OF_FORCE):
        raise WorkshopError(f"{PLACES_FILE} in the judge pack is not a places record. Try `git pull`.")
    return record


def in_force(tests: list[Outcome], record: Optional[dict]) -> list[Outcome]:
    """The tests that count, without those the places record puts out of force.

    A test the backlog retired, or one the step's own rule replaces, asserts a rule no longer in
    force: a lane that made the change correctly would lose it.
    """
    if record is None:
        return tests
    left_out = {name for key in OUT_OF_FORCE for name in record.get(key, [])}
    return [test for test in tests if test.name not in left_out]


def touched_files(lane: Path) -> Optional[list[str]]:
    """App files changed, added or removed since the aged commit; None when the lane has no such commit."""
    found = run(["git", "-C", str(lane), "rev-parse", "-q", "--verify", f"refs/tags/{AGED_TAG}"], timeout=60)
    if found.returncode != 0:
        return None
    changed = run(["git", "-C", str(lane), "diff", "-z", "--name-only", AGED_TAG, "--"], timeout=60)
    new = run(["git", "-C", str(lane), "ls-files", "-z", "--others", "--exclude-standard"], timeout=60)
    for done in (changed, new):
        if done.returncode != 0:
            raise WorkshopError(f"git could not list what changed in {lane.name}: {done.stderr.strip()}")
    names = {name for done in (changed, new) for name in done.stdout.split("\0") if name}
    return sorted(name for name in names if is_app_code(name))


def _occurrences(path: Path, pattern: str) -> int:
    text = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
    return len(re.findall(pattern, text))


def check_places(lane: Path, places: list[dict]) -> Places:
    """Which places still hold the old rule, and where else it shows: more copies, or other files (a heuristic)."""
    keyed = [((PurePosixPath(place["file"]).as_posix(), place["old"]), place["what"]) for place in places]
    wanted = Counter(key for key, _ in keyed)
    still_old: list[str] = []
    outside: list[str] = []
    for (name, old), count in wanted.items():
        found = _occurrences(lane / name, old)
        still_old += [what for key, what in keyed if key == (name, old)][:min(found, count)]
        if found > count:
            outside.append(f"{name} ({found - count} more)")
    place_files = {name for name, _ in wanted}
    patterns = {old for _, old in wanted}
    for name in counted_files(lane):
        found = 0 if name in place_files else sum(_occurrences(lane / name, old) for old in patterns)
        if found:
            outside.append(f"{name} ({found})")
    touched = touched_files(lane)
    extra = None if touched is None else [name for name in touched if name not in place_files]
    return Places(expected=len(places), still_old=still_old, outside=outside, extra_files=extra)


def step_prefix(step: int) -> str:
    """The file prefix of a step's own contract tests in its pack."""
    return f"step_{step:02d}_"


def check(lane_name: str, folder: Path, tests: list[Outcome], record: Optional[dict], step: int) -> Maintenance:
    """One lane's Day 180 checks; without a record, places and regressions are not confirmed."""
    own = [test for test in tests if test.name.startswith(step_prefix(step))]
    step_tests = (sum(test.outcome == PASSED for test in own), len(own))
    if record is None or lane_name not in record["lanes"]:
        return Maintenance(places=None, regressions=None, unconfirmed=[], step_tests=step_tests)
    lane = record["lanes"][lane_name]
    kept = set(lane["passing"]) - set(record.get("replaced", []))
    by_name = {test.name: test for test in tests}
    unconfirmed = sorted(f"{name} (not in the judge pack)" for name in kept - by_name.keys())
    unconfirmed += [f"{test.name}: {test.sentence}" for test in tests if test.name in kept and test.outcome == NOT_RUN]
    return Maintenance(places=check_places(folder, lane["places"]),
                       regressions=[test for test in tests if test.name in kept and test.outcome == FAILED],
                       unconfirmed=unconfirmed, step_tests=step_tests)
