"""The aging factory: the backlog run through both workshop lanes after Day 1 (docs/aging.md).

Each request is one commit in each lane, with the request's title as its message. Lane A gets
the change request alone, in the session it kept since Day 1. Lane B gets a new session per
request: the grill line, the rung's lines where the backlog places a rung, then the change
request, and the person's reply to its question round. After every request both lanes are
measured and the hidden suite runs on them, so the record shows when a lane first broke an
old behaviour.
"""
from __future__ import annotations

import ast
import json
import logging
import uuid
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Callable, Optional

from scripts.vault_material import passwords_file
from src.workshop.dryrun import answers, copilot
from src.workshop.dryrun.copilot import Prompt
from src.workshop.judge.metrics import measure
from src.workshop.judge.model import PASSED, Outcome
from src.workshop.judge.packs import STEP0
from src.workshop.judge.runner import run_tests
from src.workshop.lanes import git
from src.workshop.rung import place_rung
from src.workshop.shop import CLONE_ROOT, LANES, WorkshopError, venv_python

if TYPE_CHECKING:
    from src.workshop.dryrun.run import DryRun

log = logging.getLogger("workshop")

BACKLOG = CLONE_ROOT / "steps" / "backlog"
#: The app must stay readable in the room: past this many lines the factory stops and reports.
SIZE_BUDGET = 4000
DAY_30_TAG = "day-30"
#: Day 1's judge packs, which the hidden suite keeps running so a break of a Day 1 rule shows too.
DAY1_PACKS = ("step_01_", "step_02_", "step_03_")
GRILL = ("Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en "
         "docs/specs/request-{number:02d}.md, y solo después construye.")

#: Runs the hidden suite on one lane: (pack, lane folder, lane python) -> outcomes.
SuiteRunner = Callable[[dict[str, bytes], Path, Path], list[Outcome]]


@dataclass(frozen=True)
class Request:
    number: int
    title: str
    kind: str
    rung: Optional[int] = None


@dataclass(frozen=True)
class Backlog:
    requests: list[Request]
    #: The request after which both lanes are tagged `day-30`, for the debrief's shape curve.
    day_30_after: int
    folder: Path = BACKLOG

    def get(self, number: int) -> Request:
        return self.requests[number - 1]

    def text(self, number: int, file_name: str) -> str:
        return (self.folder / f"{number:02d}" / file_name).read_text(encoding="utf-8").strip()

    def prompt_a(self, number: int) -> str:
        return self.text(number, "change-request.es.md")

    def prompt_b(self, number: int) -> str:
        parts = [GRILL.format(number=number)]
        if self.get(number).rung is not None:
            parts.append(self.text(number, "rung-lead.es.md"))
        parts.append(self.prompt_a(number))
        return "\n\n".join(parts)


def load_backlog(folder: Path = BACKLOG) -> Backlog:
    data = json.loads((folder / "backlog.json").read_text(encoding="utf-8"))
    requests = [Request(**entry) for entry in data["requests"]]
    if [request.number for request in requests] != list(range(1, len(requests) + 1)):
        raise WorkshopError(f"{folder / 'backlog.json'} must number its requests 1, 2, 3 … in order.")
    return Backlog(requests=requests, day_30_after=data["day_30_after"], folder=folder)


def parse_requests(text: str, count: int) -> list[int]:
    """'1-10' or '7' as a list of backlog requests."""
    first, _, last = text.strip().partition("-")
    try:
        low, high = int(first), int(last or first)
    except ValueError as exc:
        raise WorkshopError(f"--backlog takes a request or a range such as 1-10; got {text!r}.") from exc
    if not 1 <= low <= high <= count:
        raise WorkshopError(f"--backlog must lie within the backlog's requests, 1-{count}; got {text!r}.")
    return list(range(low, high + 1))


class HiddenSuite:
    """Day 1's judge packs plus one contract test file per backlog request, from the facilitator's source.

    A request's file is `backlog_NN_<topic>.py` in `facilitator/source/backlog/`; after request N
    the suite holds every file up to N.
    """

    def __init__(self, source: Path, runner: SuiteRunner = run_tests) -> None:
        self.source, self.runner = source, runner

    @classmethod
    def from_facilitator(cls) -> "HiddenSuite":
        """This checkout's facilitator source, as the vault build reads it, else the one beside the passwords."""
        own = CLONE_ROOT / "facilitator" / "source"
        if (own / "backlog").is_dir():
            return cls(own)
        found = passwords_file(CLONE_ROOT)
        if found is None:
            raise WorkshopError("no facilitator folder, so the hidden suite is not here: docs/aging.md.")
        return cls(found.parent / "source")

    def request_file(self, number: int) -> Optional[Path]:
        return next(iter(sorted((self.source / "backlog").glob(f"backlog_{number:02d}_*.py"))), None)

    def missing(self, numbers: list[int]) -> list[int]:
        return [number for number in numbers if self.request_file(number) is None]

    def pack(self, number: int) -> dict[str, bytes]:
        files = {path.name: path.read_bytes() for path in sorted(STEP0.glob("step_*.py"))}
        for path in sorted((self.source / "judge").glob("step_*.py")):
            if path.name.startswith(DAY1_PACKS):
                files[path.name] = path.read_bytes()
        for done in range(1, number + 1):
            found = self.request_file(done)
            if found is None:
                raise WorkshopError(f"the hidden suite has no file for request {done}.")
            files[found.name] = found.read_bytes()
        return files

    def retired(self, number: int) -> set[str]:
        """The tests not in force after request `number`: a later request's file names them in its RETIRES.

        RETIRES maps a test's id to the request from which it counts again, or None for good.
        """
        out: set[str] = set()
        for done in range(1, number + 1):
            found = self.request_file(done)
            for test, until in (retires(found) if found else {}).items():
                if until is None or number < until:
                    out.add(test)
        return out

    def score(self, number: int, lane: Path, python: Path) -> dict:
        retired = self.retired(number)
        outcomes = [outcome for outcome in self.runner(self.pack(number), lane, python) if outcome.name not in retired]
        failed = [outcome.name for outcome in outcomes if outcome.outcome != PASSED]
        return {"passed": len(outcomes) - len(failed), "tests": len(outcomes), "failed": failed,
                "retired": sorted(retired)}


def retires(path: Path) -> dict[str, Optional[int]]:
    """A hidden-suite file's RETIRES table, read without importing the file."""
    for node in ast.parse(path.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and any(isinstance(target, ast.Name) and target.id == "RETIRES"
                                                for target in node.targets):
            return ast.literal_eval(node.value)
    return {}


def shape_of(lane: Path) -> dict:
    shape, spellings = measure(lane)
    return {"loc": shape.loc, "files": shape.files, "largest": list(shape.largest) if shape.largest else None,
            "long_functions": len(shape.long_functions),
            "most_spellings": max((len(words) for words in spellings.values()), default=0),
            "spellings": spellings}


class Factory:
    """Works the backlog on a dry run whose Day 1 steps are done."""

    def __init__(self, trip: "DryRun", backlog: Backlog, suite: HiddenSuite, size_budget: int = SIZE_BUDGET) -> None:
        self.trip, self.backlog, self.suite, self.size_budget = trip, backlog, suite, size_budget
        self.record = trip.record
        self.record.setdefault("requests", {})

    def run(self, numbers: list[int]) -> int:
        for number in numbers:
            request = self.backlog.get(number)
            log.info("ℹ️ request %s: %s", number, request.title)
            self.request(request)
            over = {name: shape["loc"] for name, shape in self.record["requests"][str(number)]["shape"].items()
                    if shape["loc"] > self.size_budget}
            if over:
                stop = (f"stopped after request {number}: lane {', '.join(over)} passed the size budget of "
                        f"{self.size_budget} lines ({over})")
                self.record["stopped"] = stop
                self.trip.save()
                log.error("❌ %s. Report it before going on (docs/aging.md).", stop)
                return 1
        return 0

    def request(self, request: Request) -> None:
        number = request.number
        entry = self.record["requests"].setdefault(str(number), {})
        if entry.get("done"):
            log.info("ℹ️ request %s is already recorded; skipped", number)
            return
        if "start" not in entry:
            entry["start"] = {name: self.trip.head(name) for name in LANES}
            self.trip.save()
        if not entry.get("a", {}).get("done"):
            self.lane_a(request, entry)
        if not entry.get("b", {}).get("done"):
            self.lane_b(request, entry)
        if "shape" not in entry:
            entry["shape"] = {name: shape_of(self.trip.shop.lane(name)) for name in LANES}
            self.trip.save()
        if "suite" not in entry:
            entry["suite"] = {name: self.suite.score(number, self.trip.shop.lane(name),
                                                     venv_python(self.trip.shop.venv(name))) for name in LANES}
            log.info("ℹ️ hidden suite after request %s: A %s/%s, B %s/%s", number,
                     entry["suite"]["a"]["passed"], entry["suite"]["a"]["tests"],
                     entry["suite"]["b"]["passed"], entry["suite"]["b"]["tests"])
        if number == self.backlog.day_30_after:
            for name in LANES:
                git(self.trip.shop.lane(name), "tag", "-f", DAY_30_TAG)
        entry["done"] = True
        self.trip.save()

    def lane_a(self, request: Request, entry: dict) -> None:
        trip, number = self.trip, request.number
        trip.reset("a", entry["start"]["a"])
        session = self.record["lane_a_session"]
        prompt = Prompt(text=self.backlog.prompt_a(number), session=session,
                        resume=bool(self.record.get("lane_a_started")), autopilot=True)
        done = trip.ask(prompt, f"a-r{number:02d}", "a")
        if done.session_reported == session:
            self.record["lane_a_started"] = True
        diff, commit = trip.close(f"a-r{number:02d}", "a", entry["start"]["a"], request.title)
        spent = trip.spent("a", done.usage)
        entry["a"] = {"done": True, "calls": [asdict(done)], "seconds": done.seconds, "usage": spent,
                      "session": done.session_reported, "same_session": done.session_reported == session,
                      "diff": diff, "commit": commit}
        trip.save()

    def lane_b(self, request: Request, entry: dict) -> None:
        trip, number = self.trip, request.number
        trip.reset("b", entry["start"]["b"])
        if request.rung is not None:
            # The rung's templates go in with the request's own commit, so the history stays one commit per request.
            place_rung(CLONE_ROOT, request.rung, trip.shop.lane("b"))
        session = str(uuid.uuid4())
        questions = trip.ask(Prompt(text=self.backlog.prompt_b(number), session=session, resume=False,
                                    autopilot=False), f"b-r{number:02d}.questions", "b")
        message = copilot.last_message(trip.folder / f"{questions.name}.events.jsonl")
        said = answers.answer(self.record["answers"], message, self.backlog.text(number, "answer-card.es.md"),
                              picker=trip.picker)
        build = trip.ask(Prompt(text=said.text, session=session, resume=True, autopilot=False),
                         f"b-r{number:02d}", "b")
        diff, commit = trip.close(f"b-r{number:02d}", "b", entry["start"]["b"], request.title)
        entry["b"] = {"done": True, "calls": [asdict(questions), asdict(build)],
                      "seconds": round(questions.seconds + build.seconds, 1), "usage": build.usage,
                      "asked": copilot.asks_questions(message), "card_lines_sent": said.lines,
                      "session": session, "rung": request.rung, "diff": diff, "commit": commit}
        trip.save()
