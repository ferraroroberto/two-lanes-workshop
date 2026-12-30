"""Facilitator only: freeze and seal the aged apps at one request count, for Day 180 dry runs on it.

    python -m scripts.checkpoint freeze --request 54 --runs g1 g2 g3
    python -m scripts.checkpoint seal --request 54

`freeze` picks the run by the selection rule (docs/aging.md): the median lane A hidden-suite score
after that request, the earlier run on a tie. It copies that run's two lanes as they stood then into
the git-ignored `dryrun/runs/checkpoints/54/day180/`. Write the places records there, then `seal`
builds the checkpoint's own vault beside them, with the packs and the passwords of the shipped one.
The committed `data/vault/` is never touched. Exit codes as in `scripts.freeze_day180`.
"""
from __future__ import annotations

import argparse
import json
import logging
import re
import sys
from pathlib import Path
from typing import Optional

from scripts import vault_material as material
from scripts.freeze_day180 import freeze
from src.workshop.dryrun.records import CHECKPOINTS, RUNS, load_json
from src.workshop.judge.packs import LAST_STEP
from src.workshop.shop import CLONE_ROOT, DAY180_FIRST_STEP, WorkshopError

log = logging.getLogger("workshop")

SOURCE = CLONE_ROOT / "facilitator" / "source"
GUIDE = Path("data") / "steps" / "rounds" / f"{material.DAY180}.md"


def median_run(scores: dict[str, int]) -> str:
    """The run with the median score, given in the order the runs were named; the earlier one on a tie."""
    if len(scores) % 2 == 0:
        raise WorkshopError("the selection rule needs an odd number of runs.")
    median = sorted(scores.values())[len(scores) // 2]
    return next(name for name, score in scores.items() if score == median)


def lane_a_scores(names: list[str], request: int, runs: Path = RUNS) -> dict[str, int]:
    scores = {}
    for name in names:
        entry = load_json(runs / name / "run.json").get("requests", {}).get(str(request), {})
        if not entry.get("done"):
            raise WorkshopError(f"run {name} has not finished request {request}.")
        scores[name] = entry["suite"]["a"]["passed"]
    return scores


def unmatched_places(source: dict[str, bytes]) -> list[str]:
    """Places whose pattern is not in the aged app: the judge would read them as changed before anyone changed them."""
    missing = []
    for step in range(DAY180_FIRST_STEP, LAST_STEP + 1):
        record = json.loads(source[f"{material.DAY180}/places-{step:02d}.json"].decode("utf-8"))
        for name, lane in record["lanes"].items():
            for place in lane["places"]:
                aged = source.get(f"{material.DAY180}/{name.upper()}/{place['file']}", b"").decode("utf-8")
                if not re.search(place["old"], aged):
                    missing.append(f"step {step}, lane {name.upper()}: {place['what']} ({place['file']})")
    return missing


def seal(folder: Path, source_folder: Path, clone: Path = CLONE_ROOT) -> int:
    passwords_path = material.passwords_file(clone)
    if passwords_path is None:
        raise WorkshopError("no passwords file, so the checkpoint cannot be sealed.")
    passwords = material.read_passwords(passwords_path)
    source = {name: data for name, data in material.read_tree(source_folder).items()
              if not name.startswith(f"{material.DAY180}/")}
    # Read from the checkpoint's own folder, so the aged apps keep their bytes and their commits still match.
    source.update({name: data for name, data in material.read_tree(folder).items()
                   if name.startswith(f"{material.DAY180}/")})
    absent = [step for step in range(DAY180_FIRST_STEP, LAST_STEP + 1)
              if f"{material.DAY180}/places-{step:02d}.json" not in source]
    if absent:
        raise WorkshopError(f"{folder / material.DAY180} has no places record for steps {absent}.")
    if missing := unmatched_places(source):
        raise WorkshopError("these places are not in the aged apps: " + "; ".join(missing))
    zips = material.contents(source, clone)
    wanted = [material.DAY180_ZIP, *(f"judge-{step:02d}.zip" for step in range(DAY180_FIRST_STEP, LAST_STEP + 1))]
    for part in (folder / "data" / "vault", (folder / GUIDE).parent):
        # runtime-write-exempt: the checkpoint's own git-ignored folder, asked for by number
        part.mkdir(parents=True, exist_ok=True)
    for name in wanted:
        material.seal(folder / "data" / "vault" / name, zips[name], passwords[material.password_key(name)])
    # runtime-write-exempt: the checkpoint's own git-ignored folder, asked for by number
    (folder / GUIDE).write_bytes((clone / GUIDE).read_bytes())
    log.info("✅ checkpoint sealed in %s: %s", folder / "data" / "vault", ", ".join(wanted))
    return 0


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Freeze or seal one aging checkpoint for Day 180 dry runs.")
    parser.add_argument("action", choices=("freeze", "seal"))
    parser.add_argument("--request", type=int, required=True, help="the request count of the checkpoint")
    parser.add_argument("--runs", nargs="+", help="with freeze: the factory runs to choose from, in the order they ran")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout, force=True)
    folder = CHECKPOINTS / f"{args.request:02d}"
    try:
        if args.action == "seal":
            return seal(folder, SOURCE)
        if not args.runs:
            raise WorkshopError("freeze needs --runs.")
        scores = lane_a_scores(args.runs, args.request)
        chosen = median_run(scores)
        log.info("ℹ️ request %s: lane A scores %s, so %s is the checkpoint's run", args.request, scores, chosen)
        return freeze(chosen, SOURCE, at_request=args.request, target=folder / material.DAY180)
    except WorkshopError as exc:
        log.error("❌ checkpoint: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
