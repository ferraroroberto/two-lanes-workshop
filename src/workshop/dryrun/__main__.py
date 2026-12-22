"""`python -m src.workshop.dryrun`: the facilitator's dry run. Participants never run it."""
from __future__ import annotations

import argparse
import logging
import sys
from typing import Optional

from src.workshop.dryrun.answers import ASKED, CARD, MODES
from src.workshop.dryrun.copilot import MODEL_ID
from src.workshop.dryrun.day180 import (
    checkpoint_folder,
    day180_run,
    parse_day180_steps,
)
from src.workshop.dryrun.factory import SIZE_BUDGET, load_backlog, parse_requests
from src.workshop.dryrun.run import (
    DEFAULT_BUDGET,
    DEFAULT_TIMEOUT_MIN,
    Options,
    dry_run,
    parse_steps,
)
from src.workshop.shop import WorkshopError

log = logging.getLogger("workshop")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="dryrun", description="Run both workshop lanes on the Copilot CLI.")
    parser.add_argument("--steps", help="a step or a range, such as 1-2 (default: 1-3, or 4-7 with --day180)")
    parser.add_argument("--day180", action="store_true",
                        help="run Day 180's steps on the sealed aged round, each from the aged commit")
    parser.add_argument("--checkpoint", metavar="REQUEST", type=int,
                        help="with --day180, run on this sealed aging checkpoint instead of the shipped round")
    parser.add_argument("--backlog", help="then these backlog requests, such as 1-10: the aging factory (docs/aging.md)")
    parser.add_argument("--answers", choices=MODES,
                        help=f"how lane B's questions are answered in a new run: '{ASKED}', only the card lines "
                             f"that answer them, or '{CARD}', the whole card (default: {ASKED} with --backlog, "
                             f"else {CARD})")
    parser.add_argument("--size-budget", type=int, default=SIZE_BUDGET,
                        help=f"stop when a lane's app passes this many lines (default {SIZE_BUDGET})")
    parser.add_argument("--run", dest="name", help="name of a new run (default: the date and time)")
    parser.add_argument("--resume-run", metavar="NAME", help="continue this run after its last finished phase")
    parser.add_argument("--budget", type=float, default=DEFAULT_BUDGET,
                        help=f"refuse a run whose estimate is over this many premium requests (default {DEFAULT_BUDGET:.0f})")
    parser.add_argument("--model", default=MODEL_ID, help=f"Copilot CLI model id (default {MODEL_ID})")
    parser.add_argument("--timeout", type=float, default=DEFAULT_TIMEOUT_MIN,
                        help=f"minutes one agent call may take (default {DEFAULT_TIMEOUT_MIN:.0f})")
    return parser


def main(argv: Optional[list[str]] = None) -> int:
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8", errors="replace")
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout, force=True)
    args = build_parser().parse_args(argv)
    try:
        if args.day180:
            if args.backlog:
                raise WorkshopError("--day180 runs the sealed aged round; it takes no --backlog.")
            return day180_run(Options(steps=parse_day180_steps(args.steps), name=args.resume_run or args.name,
                                      resume=bool(args.resume_run), budget=args.budget, model=args.model,
                                      timeout_s=args.timeout * 60, answers=args.answers or ASKED,
                                      checkpoint=checkpoint_folder(args.checkpoint)))
        if args.checkpoint is not None:
            raise WorkshopError("--checkpoint goes with --day180.")
        backlog = parse_requests(args.backlog, len(load_backlog().requests)) if args.backlog else []
        options = Options(steps=parse_steps(args.steps or "1-3"), name=args.resume_run or args.name,
                          resume=bool(args.resume_run), budget=args.budget, model=args.model,
                          timeout_s=args.timeout * 60, backlog=backlog,
                          answers=args.answers or (ASKED if backlog else CARD), size_budget=args.size_budget)
        return dry_run(options)
    except WorkshopError as exc:
        log.error("❌ %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
