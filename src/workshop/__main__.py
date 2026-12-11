"""The one entry point: parses the command and turns its outcome into an exit code.

0 done, 1 failed, 2 wrong usage, 3 not confirmed.
"""
from __future__ import annotations

import argparse
import logging
import sys
from typing import Optional

from src.workshop.shop import LANES, ROUNDS, Workshop, WorkshopError, default_workshop

log = logging.getLogger("workshop")

def _setup(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.setup_command import setup

    return setup(shop)


def _open(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.rounds import open_round

    return open_round(shop, args.day, open_windows=not args.no_open)


def _reset(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.rounds import reset_lane

    return reset_lane(shop, args.lane)


def _rung(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.rung import copy_rung

    return copy_rung(shop, args.step)


def _rescue(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.rescue import rescue

    return rescue(shop, args.step)


def _bug(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.bug import replay_both

    return replay_both(shop)


def _judge(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.judge.command import judge

    return judge(shop, args.step, explain=args.explain)


def _selfcheck(shop: Workshop, args: argparse.Namespace) -> int:
    from src.workshop.selfcheck import selfcheck

    return selfcheck(shop)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="workshop", description="Two Lanes workshop commands.")
    commands = parser.add_subparsers(dest="command", required=True, metavar="command")

    setup = commands.add_parser("setup", help="one-time install: the environment and the app's packages")
    setup.set_defaults(run=_setup)

    opening = commands.add_parser("open", help="open a round: unlock it once, then open its two windows")
    opening.add_argument("day", type=str.lower, choices=ROUNDS, help="the round: day1 or day180")
    opening.add_argument("--no-open", action="store_true", help="do not open VS Code")
    opening.set_defaults(run=_open)

    reset = commands.add_parser("reset", help="put a Day 180 sandbox back at its aged commit")
    reset.add_argument("lane", type=str.lower, choices=LANES, help="the workshop lane: a or b")
    reset.set_defaults(run=_reset)

    rung = commands.add_parser("rung", help="copy a step's rung templates into lane B")
    rung.add_argument("step", type=int, help="step number, 1 to 7")
    rung.set_defaults(run=_rung)

    rescue = commands.add_parser("rescue", help="reset lane B to the start of a step")
    rescue.add_argument("step", type=int, help="step number, 2 to 7")
    rescue.set_defaults(run=_rescue)

    bug = commands.add_parser("bug", help="replay the step 7 scenario in both lanes")
    bug.set_defaults(run=_bug)

    judge = commands.add_parser("judge", help="score both workshop lanes for a step")
    judge.add_argument("step", help="step number, 0 to 7, or 'final'")
    judge.add_argument("--explain", action="store_true", help="also write judge-N.md with a prompt for a read-only chat")
    judge.set_defaults(run=_judge)

    selfcheck = commands.add_parser("selfcheck", help="check that this laptop is ready")
    selfcheck.set_defaults(run=_selfcheck)
    return parser


def _configure_output() -> None:
    # A Windows console is rarely UTF-8, and a redirected one never is.
    for stream in (sys.stdout, sys.stderr):
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure:
            reconfigure(encoding="utf-8", errors="replace")
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout, force=True)


def main(argv: Optional[list[str]] = None) -> int:
    _configure_output()
    args = build_parser().parse_args(argv)
    try:
        return args.run(default_workshop(), args)
    except WorkshopError as exc:
        log.error("❌ %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
