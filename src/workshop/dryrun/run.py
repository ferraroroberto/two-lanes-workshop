"""Drive both workshop lanes through the steps on the Copilot CLI and record every number.

Lane A keeps one session for the whole run, on autopilot. Lane B gets its rung, then a new
session per step: the question round, then the person's reply, read off the step's answer
card when the agent asked something. After each step:
the diff per lane, the judge, the time and the usage. `run.json` is saved after every phase,
so a killed run continues where it stopped (docs/dry-run.md).
"""
from __future__ import annotations

import logging
import tempfile
import time
import uuid
from dataclasses import asdict, dataclass, field
from pathlib import Path
from typing import Callable, Optional

from scripts.vault_material import passwords_file, read_passwords
from src.workshop.dryrun import answers, copilot
from src.workshop.dryrun.answers import CARD, Picker
from src.workshop.dryrun.copilot import MULTIPLIER, UNKNOWN, Call, Prompt
from src.workshop.dryrun.factory import SIZE_BUDGET, Factory, HiddenSuite, load_backlog
from src.workshop.dryrun.records import RUNS, load_json, save_json, save_text
from src.workshop.judge.command import judge, load_results
from src.workshop.judge.model import PASSED
from src.workshop.lanes import commit_all, git
from src.workshop.rounds import open_round
from src.workshop.rung import copy_rung
from src.workshop.setup_command import setup
from src.workshop.shop import (
    CLONE_ROOT,
    DAY180_FIRST_STEP,
    EXIT_NOT_CONFIRMED,
    LANES,
    Workshop,
    WorkshopError,
    run,
)
from src.workshop.vault import store_key
from src.workshop.writes import move_folder

log = logging.getLogger("workshop")

#: Model calls one lane is expected to make in one step, for the budget estimate.
CALLS_PER_LANE_STEP = 5
DEFAULT_BUDGET = 200.0
#: Long enough for an agent that has lost its way; the room's hard stop is 7 minutes of agent time.
DEFAULT_TIMEOUT_MIN = 30.0
LANES_ROOT = Path(tempfile.gettempdir()) / "two-lanes-dryrun"
#: The dry run drives the Day 1 round, whose steps run from 1 up to Day 180's first.
LAST_DRY_RUN_STEP = DAY180_FIRST_STEP - 1
MULTIPLIER_SOURCE = "probe of 2026-12-10, docs/dry-run.md"

Agent = Callable[..., Call]


@dataclass(frozen=True)
class Options:
    steps: list[int]
    name: Optional[str]
    resume: bool
    budget: float
    model: str
    timeout_s: float
    runs: Path = RUNS
    lanes_root: Path = LANES_ROOT
    #: Backlog requests to work after the Day 1 steps: the aging factory (docs/aging.md).
    backlog: list[int] = field(default_factory=list)
    answers: str = CARD
    size_budget: int = SIZE_BUDGET
    #: A folder with its own sealed vault, for a Day 180 run on a checkpoint instead of the shipped round.
    checkpoint: Optional[Path] = None


def parse_steps(text: str) -> list[int]:
    """'1-3' or '3' as a list of Day 1 steps."""
    first, _, last = text.strip().partition("-")
    try:
        low, high = int(first), int(last or first)
    except ValueError as exc:
        raise WorkshopError(f"--steps takes a step or a range such as 1-3; got {text!r}.") from exc
    if not 1 <= low <= high <= LAST_DRY_RUN_STEP:
        raise WorkshopError(f"--steps must lie within Day 1's steps, 1-{LAST_DRY_RUN_STEP}; got {text!r}.")
    return list(range(low, high + 1))


def estimate(steps: int, multiplier: float = MULTIPLIER) -> float:
    """Premium requests the run is expected to spend: steps × lanes × calls × the model's multiplier."""
    return steps * len(LANES) * CALLS_PER_LANE_STEP * multiplier


def delta(now: dict, before: Optional[dict]) -> dict:
    """What one step spent, from the session's totals after it and before it."""
    spent: dict[str, object] = {}
    for name, value in now.items():
        earlier = (before or {}).get(name, 0)
        known = isinstance(value, (int, float)) and isinstance(earlier, (int, float))
        spent[name] = round(value - earlier, 6) if known else UNKNOWN
    return spent


def cli_version() -> str:
    try:
        done = run(["copilot", "--version"], timeout=60)
    except WorkshopError:
        return UNKNOWN
    words = [word.rstrip(".") for word in done.stdout.split() if word[:1].isdigit()]
    return words[0] if done.returncode == 0 and words else UNKNOWN


def facilitator_passwords() -> dict[str, str]:
    found = passwords_file(CLONE_ROOT)
    if found is None:
        raise WorkshopError("no vault passwords file, so the judge cannot run: docs/facilitator-guide.md#vault.")
    return read_passwords(found)


class DryRun:
    """One run: its record, its lanes and the agents that work them."""

    def __init__(self, record: dict, folder: Path, options: Options, passwords: dict[str, str],
                 agent: Agent = copilot.call, picker: Picker = answers.ask_picker) -> None:
        self.record, self.folder, self.options = record, folder, options
        self.passwords, self.agent, self.picker = passwords, agent, picker
        home = Path(record["lanes"])
        # Beside the run's folder, never above its sandboxes, as on a participant's laptop.
        self.shop = Workshop(clone=CLONE_ROOT, home=home, keep=home.with_name(f"{home.name}-keep"))

    def save(self) -> None:
        save_json(self.folder / "run.json", self.record)

    def prepare(self) -> None:
        if self.record.get("setup_done"):
            return
        log.info("ℹ️ creating a fresh Day 1 round in %s", self.shop.home)
        setup(self.shop)
        stale = self.shop.round_folder
        if stale.exists():
            move_folder(stale, stale.with_name(f"{stale.name}.old-{time.strftime('%Y%m%d-%H%M%S')}"))
        open_round(self.shop, self.shop.day, open_windows=False)
        self.record["setup_done"] = True
        self.save()

    def ask(self, prompt: Prompt, name: str, lane: str) -> Call:
        """One call, tried once more when it failed on the network before doing any work."""
        done = self._send(prompt, name, lane)
        error = copilot.network_error(done, self.folder)
        if error is None:
            if done.exit_code not in (0, None) and done.session_reported is None:
                # Recorded as done, a call that never started would pass for a lane that built nothing.
                raise WorkshopError(f"the CLI refused {name} before it started (exit {done.exit_code}): "
                                    f"see {self.folder / f'{name}.stderr.txt'}. Resume the run once it is fixed.")
            return done
        log.warning("⚠️ %s: network error (%s); trying once more", name, error)
        # A session the failed call already opened is resumed, never opened a second time.
        again = Prompt(text=prompt.text, session=prompt.session, autopilot=prompt.autopilot,
                       resume=prompt.resume or done.session_reported == prompt.session)
        retried = self._send(again, f"{name}.retry", lane)
        retried.retry_of = {**asdict(done), "error": error}
        return retried

    def _send(self, prompt: Prompt, name: str, lane: str) -> Call:
        env = copilot.isolated_env(self.shop.home / "copilot-profile", self.shop.venv(lane))
        log.info("ℹ️ %s: sending %s", name, "the reply" if prompt.resume and lane == "b" else "the prompt")
        done = self.agent(prompt, name=name, lane=self.shop.lane(lane), folder=self.folder, env=env,
                          model=self.record["model"], timeout=self.options.timeout_s)
        state = "timed out" if done.timed_out else f"exit {done.exit_code}"
        log.info("ℹ️ %s: %s after %.0f s", name, state, done.seconds)
        return done

    def step(self, number: int) -> None:
        step = self.record["steps"].setdefault(str(number), {})
        if step.get("done"):
            log.info("ℹ️ step %s is already recorded; skipped", number)
            return
        if "start" not in step:
            step["start"] = {name: self.head(name) for name in LANES}
            self.save()
        if not step.get("a", {}).get("done"):
            self.lane_a(number, step)
        if not step.get("b", {}).get("done"):
            self.lane_b(number, step)
        if not step.get("judge", {}).get("done"):
            self.judge(number, step)
        step["done"] = True
        self.save()

    def head(self, name: str) -> str:
        return head(self.shop.lane(name))

    def reset(self, name: str, commit: str) -> None:
        reset(self.shop.lane(name), commit)

    def spent(self, name: str, usage: dict) -> dict:
        """What the lane's long session spent on this call; lane A's totals carry on across calls."""
        spent = delta(usage, self.record.get(f"lane_{name}_totals"))
        self.record[f"lane_{name}_totals"] = usage
        return spent

    def lane_a(self, number: int, step: dict) -> None:
        self.reset("a", step["start"]["a"])
        session = self.record["lane_a_session"]
        prompt = Prompt(text=step_text(number, "prompt-a.es.md"), session=session,
                        resume=bool(self.record.get("lane_a_started")), autopilot=True)
        done = self.ask(prompt, f"a-{number:02d}", "a")
        if done.session_reported == session:
            self.record["lane_a_started"] = True
        diff, commit = self.close(f"a-{number:02d}", "a", step["start"]["a"], f"dry run step {number}")
        spent = self.spent("a", done.usage)
        step["a"] = {"done": True, "calls": [asdict(done)], "seconds": done.seconds, "usage": spent,
                     "session": done.session_reported, "resumed": prompt.resume,
                     "same_session": done.session_reported == session, "diff": diff, "commit": commit}
        self.save()

    def lane_b(self, number: int, step: dict) -> None:
        lane = self.shop.lane("b")
        if "rung" not in step:
            reset(lane, step["start"]["b"])
            copy_rung(self.shop, number)
            commit_all(lane, f"rung {number}")
            step["rung"] = head(lane)
            self.save()
        reset(lane, step["rung"])
        session = str(uuid.uuid4())
        questions = self.ask(Prompt(text=step_text(number, "prompt-b.es.md"), session=session, resume=False,
                                    autopilot=False), f"b-{number:02d}.questions", "b")
        message = copilot.last_message(self.folder / f"{questions.name}.events.jsonl")
        said = answers.answer(self.record.get("answers", CARD), message, step_text(number, "answer-card.es.md"),
                              picker=self.picker)
        build = self.ask(Prompt(text=said.text, session=session, resume=True, autopilot=False), f"b-{number:02d}", "b")
        earlier = {self.record["steps"][str(n)].get("b", {}).get("session") for n in range(1, number)
                   if str(n) in self.record["steps"]}
        diff, commit = self.close(f"b-{number:02d}", "b", step["rung"], f"dry run step {number}")
        step["b"] = {"done": True, "calls": [asdict(questions), asdict(build)],
                     "seconds": round(questions.seconds + build.seconds, 1), "usage": build.usage,
                     "asked": copilot.asks_questions(message), "card_lines_sent": said.lines, "session": session,
                     "new_session": session not in earlier
                     and questions.session_reported == session and build.session_reported == session,
                     "diff": diff, "commit": commit}
        self.save()

    def close(self, label: str, name: str, base: str, message: str) -> tuple[str, str]:
        """Save what the lane's agent changed since `base` as `<label>.diff`, then commit it as `message`."""
        lane = self.shop.lane(name)
        git(lane, "add", "-A")
        diff = f"{label}.diff"
        save_text(self.folder / diff, git(lane, "diff", "--cached", base))
        commit_all(lane, message)
        return diff, head(lane)

    def judge(self, number: int, step: dict) -> None:
        store_key(self.shop.keys, f"judge-{number:02d}.zip", self.passwords[f"STEP_{number}"])
        judge(self.shop, str(number), ask=_nobody_types, answer=lambda: None, copy=False)
        results = load_results(self.shop.home / "results.jsonl")
        if not results or results[-1].get("step") != str(number):
            raise WorkshopError(f"the judge left no record for step {number}.")
        result = results[-1]
        name = f"judge-{number:02d}.json"
        save_json(self.folder / name, result)
        passed = {lane: sum(test["outcome"] == PASSED for test in score["tests"])
                  for lane, score in result["lanes"].items()}
        open_passed = {lane: sum(test["outcome"] == PASSED for test in score["tests"] if test.get("open_rule"))
                       for lane, score in result["lanes"].items()}
        open_total = sum(bool(test.get("open_rule")) for test in result["lanes"]["a"]["tests"])
        step["judge"] = {"done": True, "score_line": result["score_line"], "summary": result["summary"],
                         "passed": passed, "tests": len(result["lanes"]["a"]["tests"]),
                         "open_passed": open_passed, "open_tests": open_total, "file": name}
        log.info("\n%s\n", result["score_line"])
        self.save()


def _nobody_types(prompt: str) -> str:
    raise WorkshopError(f"the judge asked for a password ({prompt.strip()}) that the dry run should have stored.")


def step_text(number: int, file_name: str) -> str:
    return (CLONE_ROOT / "data" / "steps" / f"{number:02d}" / file_name).read_text(encoding="utf-8").strip()


def head(lane: Path) -> str:
    return git(lane, "rev-parse", "HEAD").strip()


def reset(lane: Path, commit: str) -> None:
    """Put the lane back at `commit`, dropping what an interrupted agent left behind."""
    if head(lane) == commit and not git(lane, "status", "--porcelain").strip():
        return
    log.warning("⚠️ %s: undoing an unfinished attempt, back to %s", lane.name, commit[:8])
    git(lane, "reset", "-q", "--hard", commit)
    git(lane, "clean", "-q", "-fd")


def new_record(options: Options) -> tuple[dict, Path]:
    name = options.name or time.strftime("%Y%m%d-%H%M%S")
    folder, lanes = options.runs / name, options.lanes_root / name
    if folder.exists() or lanes.exists():
        raise WorkshopError(f"run {name} already exists; continue it with --resume-run {name}.")
    record = {"run": name, "started_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "cli_version": cli_version(),
              "model": options.model, "multiplier": MULTIPLIER, "multiplier_source": MULTIPLIER_SOURCE,
              "lanes": str(lanes), "lane_a_session": str(uuid.uuid4()), "answers": options.answers, "steps": {}}
    return record, folder


def load_or_start(options: Options) -> tuple[dict, Path]:
    if not options.resume:
        return new_record(options)
    if not options.name:
        raise WorkshopError("--resume-run needs the run's name.")
    folder = options.runs / options.name
    return load_json(folder / "run.json"), folder


def _todo(record: dict, key: str, wanted: list[int], what: str) -> list[int]:
    """The wanted steps or requests not yet recorded; raises when an earlier one never ran."""
    done = {int(number) for number, entry in record.get(key, {}).items() if entry.get("done")}
    missing = [n for n in range(1, wanted[0]) if n not in done] if wanted else []
    if missing:
        raise WorkshopError(f"{what} {missing[0]} has not run yet; each one builds on the ones before it.")
    return [n for n in wanted if n not in done]


def dry_run(options: Options, *, agent: Agent = copilot.call, suite: Optional[HiddenSuite] = None,
            picker: Picker = answers.ask_picker) -> int:
    record, folder = load_or_start(options)
    todo = _todo(record, "steps", options.steps, "step")
    requests = _todo(record, "requests", options.backlog, "request")
    day1 = {int(n) for n, step in record["steps"].items() if step.get("done")} | set(todo)
    if requests and not set(range(1, LAST_DRY_RUN_STEP + 1)) <= day1:
        raise WorkshopError(f"the backlog starts from Day 1's end state: run steps 1-{LAST_DRY_RUN_STEP} first.")
    expected = estimate(len(todo) + len(requests))
    log.info("ℹ️ estimate: %s steps and %s requests × %s lanes × about %s calls × multiplier %s = %.0f premium "
             "requests (cap %.0f)", len(todo), len(requests), len(LANES), CALLS_PER_LANE_STEP, MULTIPLIER,
             expected, options.budget)
    if expected > options.budget:
        log.error("❌ the estimate is over the --budget cap, so nothing was run.")
        return 1
    try:
        passwords = facilitator_passwords()
        if requests:
            suite = suite or HiddenSuite.from_facilitator()
            if gaps := suite.missing(list(range(1, requests[-1] + 1))):
                raise WorkshopError(f"the hidden suite has no file for requests {gaps} in {suite.source / 'backlog'}.")
    except WorkshopError as exc:
        log.error("❌ not confirmed: %s", exc)
        return EXIT_NOT_CONFIRMED
    record.setdefault("budget", options.budget)
    trip = DryRun(record, folder, options, passwords, agent, picker)
    trip.save()
    log.info("ℹ️ run %s: records in %s, lanes in %s (answers: %s)", record["run"], folder, record["lanes"],
             record.get("answers", CARD))
    trip.prepare()
    for number in todo:
        log.info("ℹ️ step %s", number)
        trip.step(number)
    if requests and suite is not None:
        code = Factory(trip, load_backlog(), suite, options.size_budget).run(requests)
        if code:
            return code
    log.info("✅ run %s recorded steps %s and requests %s", record["run"], ", ".join(map(str, options.steps)) or "-",
             ", ".join(map(str, options.backlog)) or "-")
    return 0
