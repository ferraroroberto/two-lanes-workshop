"""Facilitator only: freeze a factory run's two aged apps as the Day 180 round's source.

    python -m scripts.freeze_day180 --run f2

Copies the run's lanes, after its last request, into the git-ignored `facilitator/source/day180/A`
and `B` with their git history, tags the aged commit `day-180`, and writes `freeze.json`: the run,
the request it stopped at and, per lane, the hidden-suite tests that pass at the freeze. The vault
build then seals the round and puts those tests in every Day 180 places record ([aging](../docs/aging.md)).
Exit 0 sealed, 1 refused, 3 not confirmed (a lane or its run is missing, or the suite could not run).
"""
from __future__ import annotations

import argparse
import json
import logging
import shutil
import sys
from pathlib import Path
from typing import Optional

from scripts import vault_material as material
from src.workshop.dryrun.factory import HiddenSuite
from src.workshop.dryrun.records import RUNS, load_json
from src.workshop.judge.model import FAILED, PASSED
from src.workshop.lanes import git
from src.workshop.rounds import AGED_TAG
from src.workshop.shop import (
    CLONE_ROOT,
    EXIT_NOT_CONFIRMED,
    LANES,
    WorkshopError,
    venv_python,
)

log = logging.getLogger("workshop")

FREEZE_FILE = "freeze.json"
_LEFT_OUT = (".venv", "__pycache__", ".pytest_cache", ".ruff_cache")


def last_request(record: dict) -> int:
    """The last backlog request the run finished, each one before it finished too."""
    done = sorted(int(number) for number, entry in record.get("requests", {}).items() if entry.get("done"))
    if not done or done != list(range(1, done[-1] + 1)):
        raise WorkshopError(f"run {record.get('run')} has no unbroken run of finished requests to freeze.")
    return done[-1]


def freeze_lane(source: Path, target: Path, commit: Optional[str] = None) -> str:
    """The lane copied with its history up to `commit` (its last by default), which is tagged; the commit it froze at."""
    # runtime-write-exempt: the facilitator's git-ignored source, asked for by name
    shutil.copytree(source, target, ignore=shutil.ignore_patterns(*_LEFT_OUT))
    if commit is not None:
        git(target, "reset", "-q", "--hard", commit)
        git(target, "clean", "-q", "-fdx")
        # The requests after the checkpoint must not stay in reach of an agent that reads the history.
        git(target, "reflog", "expire", "--expire=now", "--all")
        (target / ".git" / "ORIG_HEAD").unlink(missing_ok=True)
    git(target, "tag", "-f", AGED_TAG)
    git(target, "gc", "-q", "--prune=now")
    for sample in (target / ".git" / "hooks").glob("*.sample"):
        # runtime-write-exempt: git's example hooks, which no sandbox runs
        sample.unlink()
    return git(target, "rev-parse", "HEAD").strip()


def freeze(run_name: str, source: Path, runs: Path = RUNS, suite: Optional[HiddenSuite] = None, *,
           at_request: Optional[int] = None, target: Optional[Path] = None) -> int:
    """Freeze a run after its last request, or `at_request`; into the source's Day 180 round unless `target` says."""
    record = load_json(runs / run_name / "run.json")
    request = last_request(record)
    if at_request is not None and not 1 <= at_request <= request:
        raise WorkshopError(f"run {run_name} finished request {request}; it cannot be frozen at {at_request}.")
    lanes_root = Path(record["lanes"]) / "day1"
    target = target or source / material.DAY180
    if any((target / name.upper()).exists() for name in LANES):
        raise WorkshopError(f"{target} already holds a frozen round. Move it aside yourself to freeze another.")
    commits = {name: record["requests"][str(at_request)][name]["commit"] if at_request else None for name in LANES}
    request = at_request or request
    suite = suite or HiddenSuite(source)
    retired = suite.retired(request)
    for name in LANES:
        lane = lanes_root / name.upper()
        if not (lane / ".git").is_dir():
            log.error("❌ not confirmed: run %s has no lane %s at %s", run_name, name.upper(), lane)
            return EXIT_NOT_CONFIRMED
        if git(lane, "status", "--porcelain").strip():
            raise WorkshopError(f"{lane} has uncommitted changes; a frozen lane is its last commit and nothing else.")
    freeze = {"run": run_name, "request": request, "commits": {}, "passing": {}}
    for name in LANES:
        lane = lanes_root / name.upper()
        frozen = target / name.upper()
        freeze["commits"][name] = freeze_lane(lane, frozen, commits[name])
        outcomes = [outcome for outcome in suite.runner(suite.pack(request), frozen, venv_python(lane / ".venv"))
                    if outcome.name not in retired]
        if not outcomes or any(outcome.outcome not in (PASSED, FAILED) for outcome in outcomes):
            log.error("❌ not confirmed: the hidden suite could not run in full on the frozen lane %s", name.upper())
            return EXIT_NOT_CONFIRMED
        freeze["passing"][name] = sorted(outcome.name for outcome in outcomes if outcome.outcome == PASSED)
        log.info("✅ lane %s frozen at %s: %d of %d tests in force pass", name.upper(),
                 freeze["commits"][name][:8], len(freeze["passing"][name]), len(outcomes))
    # runtime-write-exempt: the facilitator's git-ignored source, asked for by name
    (target / FREEZE_FILE).write_text(json.dumps(freeze, indent=1) + "\n", encoding="utf-8")
    log.info("✅ run %s frozen after request %s in %s. Write the places records, then build the vault.",
             run_name, request, target)
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Freeze a factory run's aged apps as the Day 180 round.")
    parser.add_argument("--run", required=True, help="the factory run that ships, by the selection rule")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout, force=True)
    try:
        return freeze(args.run, CLONE_ROOT / "facilitator" / "source")
    except WorkshopError as exc:
        log.error("❌ freeze: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
