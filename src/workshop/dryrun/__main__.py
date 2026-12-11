"""`python -m src.workshop.dryrun`: the facilitator's dry run. Participants never run it."""
from __future__ import annotations

import argparse
import logging
import sys
from typing import Optional

from src.workshop.dryrun.copilot import MODEL_ID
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
    parser.add_argument("--steps", default="1-3", help="a Day 1 step or a range, such as 1-2 (default 1-3)")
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
        options = Options(steps=parse_steps(args.steps), name=args.resume_run or args.name,
                          resume=bool(args.resume_run), budget=args.budget, model=args.model,
                          timeout_s=args.timeout * 60)
        return dry_run(options)
    except WorkshopError as exc:
        log.error("❌ %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
