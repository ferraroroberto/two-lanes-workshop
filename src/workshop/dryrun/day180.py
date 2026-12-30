"""The Day 180 dry run: both workshop lanes through steps 4 to 7 on the sealed aged round.

As in the room, each step starts from the aged commit, tagged `day-180`, in both lanes, never
from the step before. A lane is reset right before its own turn, and the other lane is off the disk
meanwhile: with no folder open around it, an agent that looks above its own finds the other app. Lane A gets the step's prompt in a new chat, on autopilot. Lane B gets its
prompt in a new chat, then the person's reply to its question round from the step's answer card.
The judge then scores both lanes with the step's pack, maintenance checks included
(docs/dry-run.md).
"""
from __future__ import annotations

import logging
import time
import uuid
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import asdict, replace
from pathlib import Path
from typing import Optional

from src.workshop.dryrun import answers, copilot
from src.workshop.dryrun.copilot import Prompt
from src.workshop.dryrun.records import CHECKPOINTS, load_json
from src.workshop.dryrun.run import (
    Agent,
    DryRun,
    Options,
    estimate,
    facilitator_passwords,
    load_or_start,
    step_text,
)
from src.workshop.judge.packs import LAST_STEP
from src.workshop.lanes import git
from src.workshop.rounds import AGED_TAG, open_round
from src.workshop.setup_command import setup
from src.workshop.shop import (
    CLONE_ROOT,
    DAY180_FIRST_STEP,
    EXIT_NOT_CONFIRMED,
    LANES,
    WorkshopError,
    run,
)
from src.workshop.vault import store_key
from src.workshop.writes import make_folder, move_folder

log = logging.getLogger("workshop")

ROUND = "day180"
STEPS = list(range(DAY180_FIRST_STEP, LAST_STEP + 1))
MOVE_TRIES, MOVE_WAIT_S = 10, 3.0


def parse_day180_steps(text: Optional[str]) -> list[int]:
    """'4-7', '5' or nothing (every Day 180 step) as a list of Day 180 steps."""
    if not text:
        return STEPS
    first, _, last = text.strip().partition("-")
    try:
        low, high = int(first), int(last or first)
    except ValueError as exc:
        raise WorkshopError(f"--steps takes a step or a range such as 4-7; got {text!r}.") from exc
    if not DAY180_FIRST_STEP <= low <= high <= LAST_STEP:
        raise WorkshopError(f"with --day180, --steps must lie within Day 180's steps, "
                            f"{DAY180_FIRST_STEP}-{LAST_STEP}; got {text!r}.")
    return list(range(low, high + 1))


def checkpoint_folder(request: Optional[int]) -> Optional[Path]:
    """Where `scripts/checkpoint.py` sealed the apps as they stood after `request`; None is the shipped round."""
    if request is None:
        return None
    folder = CHECKPOINTS / f"{request:02d}"
    if not (folder / "data" / "vault" / f"{ROUND}.zip").is_file():
        raise WorkshopError(f"{folder} holds no sealed checkpoint: seal it with scripts.checkpoint first.")
    return folder


def back_to_aged(lane: Path, commit: str) -> None:
    """The lane at its aged commit with nothing else in it, as `scripts\\reset.bat` leaves it."""
    log.info("ℹ️ %s: back to the aged commit %s", lane.name, commit[:8])
    git(lane, "reset", "-q", "--hard", commit)
    git(lane, "clean", "-q", "-fd")


def end_strays(lane: Path) -> None:
    """End what the agent left running from its lane, such as the app: it would hold the folder in place."""
    where = str(lane).replace("'", "''")
    script = (f"$lane = '{where}'; Get-CimInstance Win32_Process | Where-Object {{ $_.ProcessId -ne $PID -and "
              "(\"$($_.ExecutablePath) $($_.CommandLine)\").Contains($lane) } | "
              "ForEach-Object { taskkill /PID $_.ProcessId /T /F }")
    # security-exempt: the only value is this run's own folder, quoted for PowerShell above
    run(["powershell", "-NoProfile", "-Command", script], timeout=120)


def move_when_free(source: Path, target: Path) -> None:
    """Move a lane's folder, waiting a little for a process that has just ended to let go of it."""
    for left in range(MOVE_TRIES, 0, -1):
        try:
            move_folder(source, target)
            return
        except PermissionError as exc:
            if left == 1:
                raise WorkshopError(f"{source} is still in use, so the lanes cannot be kept apart. End what "
                                    "uses it and resume the run.") from exc
            time.sleep(MOVE_WAIT_S)


class Day180Run(DryRun):
    """One Day 180 run: the sealed round opened once, then every step from the aged commit."""

    def __init__(self, *args, **kwargs) -> None:
        super().__init__(*args, **kwargs)
        self.shop = self.shop.in_round(ROUND)
        if self.options.checkpoint is not None:
            # The round and the judge's packs are read from the vault under the shop's clone.
            self.shop = replace(self.shop, clone=self.options.checkpoint)

    def prepare(self) -> None:
        if self.record.get("setup_done"):
            return
        log.info("ℹ️ opening the sealed Day 180 round in %s", self.shop.home)
        setup(replace(self.shop, clone=CLONE_ROOT))
        store_key(self.shop.keys, f"{ROUND}.zip", self.passwords["DAY180"])
        open_round(self.shop, ROUND, open_windows=False)
        self.record["aged"] = {name: self.aged(name) for name in LANES}
        self.record["setup_done"] = True
        self.save()

    def aged(self, name: str) -> str:
        return git(self.shop.lane(name), "rev-parse", f"{AGED_TAG}^{{commit}}").strip()

    def aside(self, name: str) -> Path:
        return self.shop.keep / "aside" / self.shop.lane(name).name

    def bring_back(self) -> None:
        for name in LANES:
            if self.aside(name).exists():
                move_when_free(self.aside(name), self.shop.lane(name))

    @contextmanager
    def alone(self, name: str, step: dict) -> Iterator[None]:
        """The lane at its aged commit, with the other lane's folder out of its agent's sight."""
        self.bring_back()
        back_to_aged(self.shop.lane(name), step["start"][name])
        step.setdefault("from_aged", {})[name] = (
            self.head(name) == step["start"][name] and not git(self.shop.lane(name), "status", "--porcelain").strip())
        self.save()
        for other in LANES:
            if other != name:
                end_strays(self.shop.lane(other))
                make_folder(self.aside(other).parent)
                move_when_free(self.shop.lane(other), self.aside(other))
        try:
            yield
        finally:
            self.bring_back()

    def step(self, number: int) -> None:
        step = self.record["steps"].setdefault(str(number), {})
        if step.get("done"):
            log.info("ℹ️ step %s is already recorded; skipped", number)
            return
        step["start"] = dict(self.record["aged"])
        for name, work in (("a", self.lane_a), ("b", self.lane_b)):
            if not step.get(name, {}).get("done"):
                with self.alone(name, step):
                    work(number, step)
        self.bring_back()
        if not step.get("judge", {}).get("done"):
            self.judge(number, step)
            self.keep_maintenance(number, step)
        step["done"] = True
        self.save()

    def lane_a(self, number: int, step: dict) -> None:
        session = str(uuid.uuid4())
        started = time.monotonic()
        done = self.ask(Prompt(text=step_text(number, "prompt-a.es.md"), session=session, resume=False,
                               autopilot=True), f"a-{number:02d}", "a")
        diff, commit = self.close(f"a-{number:02d}", "a", step["start"]["a"], f"dry run step {number}")
        step["a"] = {"done": True, "calls": [asdict(done)], "seconds": round(time.monotonic() - started, 1),
                     "usage": done.usage, "session": session, "diff": diff, "commit": commit}
        self.save()

    def lane_b(self, number: int, step: dict) -> None:
        session = str(uuid.uuid4())
        started = time.monotonic()
        questions = self.ask(Prompt(text=step_text(number, "prompt-b.es.md"), session=session, resume=False,
                                    autopilot=False), f"b-{number:02d}.questions", "b")
        message = copilot.last_message(self.folder / f"{questions.name}.events.jsonl")
        said = answers.answer(self.record["answers"], message, step_text(number, "answer-card.es.md"),
                              picker=self.picker)
        build = self.ask(Prompt(text=said.text, session=session, resume=True, autopilot=False),
                         f"b-{number:02d}", "b")
        diff, commit = self.close(f"b-{number:02d}", "b", step["start"]["b"], f"dry run step {number}")
        step["b"] = {"done": True, "calls": [asdict(questions), asdict(build)],
                     "seconds": round(time.monotonic() - started, 1), "usage": build.usage,
                     "asked": copilot.asks_questions(message), "card_lines_sent": said.lines, "session": session,
                     "diff": diff, "commit": commit}
        self.save()

    def keep_maintenance(self, number: int, step: dict) -> None:
        """The judge's Day 180 figures per lane, from the record it just wrote."""
        result = load_json(self.folder / step["judge"]["file"])
        kept = {}
        for name, lane in result["lanes"].items():
            figures = lane.get("maintenance") or {}
            places = figures.get("places")
            kept[name] = {
                "step_tests": figures.get("step_tests"),
                "places": None if places is None else {
                    "expected": places["expected"], "still_old": places["still_old"],
                    "outside": places["outside"], "extra_files": places["extra_files"]},
                "regressions": None if figures.get("regressions") is None
                else [test["name"] for test in figures["regressions"]],
                "unconfirmed": figures.get("unconfirmed", []),
                "loc": lane["shape"]["loc"],
            }
        step["maintenance"] = kept
        self.save()


def day180_run(options: Options, *, agent: Agent = copilot.call,
               picker: answers.Picker = answers.ask_picker) -> int:
    record, folder = load_or_start(options)
    record.setdefault("round", ROUND)
    if record["round"] != ROUND:
        raise WorkshopError(f"run {record['run']} is a Day 1 run; a Day 180 run needs a name of its own.")
    checkpoint = str(options.checkpoint) if options.checkpoint else None
    if record.setdefault("checkpoint", checkpoint) != checkpoint:
        raise WorkshopError(f"run {record['run']} was started on another round ({record['checkpoint']}).")
    todo = [number for number in options.steps if not record["steps"].get(str(number), {}).get("done")]
    expected = estimate(len(todo))
    log.info("ℹ️ estimate: %s Day 180 steps × %s lanes = %.0f premium requests at most (cap %.0f)",
             len(todo), len(LANES), expected, options.budget)
    if expected > options.budget:
        log.error("❌ the estimate is over the --budget cap, so nothing was run.")
        return 1
    try:
        passwords = facilitator_passwords()
        if not passwords.get("DAY180"):
            raise WorkshopError("the passwords file has no DAY180 password, so the round cannot be opened.")
    except WorkshopError as exc:
        log.error("❌ not confirmed: %s", exc)
        return EXIT_NOT_CONFIRMED
    record.setdefault("budget", options.budget)
    trip = Day180Run(record, folder, options, passwords, agent, picker)
    trip.save()
    log.info("ℹ️ Day 180 run %s: records in %s, round in %s", record["run"], folder, trip.shop.round_folder)
    trip.prepare()
    for number in todo:
        log.info("ℹ️ Day 180 step %s", number)
        trip.step(number)
    log.info("✅ Day 180 run %s recorded steps %s", record["run"], ", ".join(map(str, options.steps)))
    return 0

