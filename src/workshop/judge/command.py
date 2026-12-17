"""`workshop judge N`: score both workshop lanes for a step, print what was found, keep the record.

The step names its round. The lanes are only read and run, never changed. Results go in the
participant's folder, in results.jsonl.
"""
from __future__ import annotations

import json
import logging
import re
import subprocess
import sys
from collections.abc import Callable
from dataclasses import asdict
from datetime import datetime, timezone
from pathlib import Path
from typing import Optional

from src.workshop.judge import maintenance
from src.workshop.judge.metrics import measure
from src.workshop.judge.model import LaneScore
from src.workshop.judge.packs import (
    FINAL,
    LAST_STEP,
    PLACES_FILE,
    load_pack,
    parse_step,
    step_number,
)
from src.workshop.judge.page_check import check_page
from src.workshop.judge.runner import run_tests
from src.workshop.judge.summary import numbers, score_line, summary
from src.workshop.lane_app import DidNotStart, LaneApp
from src.workshop.lanes import require_lane
from src.workshop.shop import DAY180_FIRST_STEP, LANES, NO_WINDOW, Workshop, venv_python
from src.workshop.vault import Ask, ask_password
from src.workshop.writes import append_line, put_text

log = logging.getLogger("workshop")

QUESTION = "¿Cuántos prompts has enviado en cada carril? (A y B, p. ej. 6 2): "
EXPLAIN_PROMPT = (
    "Eres un revisor de solo lectura: no cambies, crees ni borres ningún archivo y no ejecutes nada "
    "que modifique el proyecto. Tienes abiertos el carril A y el carril B. Abajo está el informe del juez "
    "para el paso {label}. Para cada comprobación que falla y para cada estado escrito de varias formas, "
    "explica en español, en pocas frases, qué hace el código, en qué archivo y línea, y por qué el juez "
    "lo cuenta así. No propongas código."
)
Answer = Callable[[], Optional[str]]


def ask_prompt_count() -> Optional[str]:
    """The participant's answer, or None when nobody is at the keyboard to give one."""
    if sys.stdin is None or not sys.stdin.isatty():
        return None
    try:
        return input(QUESTION)
    except (EOFError, KeyboardInterrupt):
        return None


def read_prompt_count(answer: Optional[str]) -> Optional[dict[str, int]]:
    found = re.findall(r"\d+", answer or "")
    return {"a": int(found[0]), "b": int(found[1])} if len(found) == 2 else None


def copy_to_clipboard(text: str) -> bool:
    """Copy for pasting into the board; a failure is said and never stops the run."""
    if sys.platform != "win32":
        log.warning("⚠️ the score line was not copied: the copy works on Windows only. Copy it by hand.")
        return False
    try:
        # clip reads UTF-16 without a byte-order mark; anything else garbles ✓ and ✗.
        done = subprocess.run(["clip"], input=text.replace("\n", "\r\n").encode("utf-16-le"), capture_output=True,
                              timeout=10, creationflags=NO_WINDOW, check=False)
    except (OSError, subprocess.TimeoutExpired) as exc:
        log.warning("⚠️ the score line was not copied (%s). Copy it by hand.", exc)
        return False
    if done.returncode != 0:
        log.warning("⚠️ the score line was not copied (clip exit %s). Copy it by hand.", done.returncode)
        return False
    return True


def judge_lane(shop: Workshop, name: str, pack: dict[str, bytes], step: int, *,
               record: Optional[dict] = None, day180: bool = False) -> LaneScore:
    """One lane's score; a Day 180 step adds the maintenance checks against the places record."""
    folder = require_lane(shop, name)
    python = venv_python(shop.venv(name))
    shape, spellings = measure(folder)
    started, error, page = True, "", None
    try:
        with LaneApp(folder, python) as app:
            page = check_page(app, step)
    except DidNotStart as exc:
        started, error = False, str(exc)
    tests = maintenance.in_force(run_tests(pack, folder, python, dead_reason=error), record)
    kept = maintenance.check(name, folder, tests, record, step) if day180 else None
    return LaneScore(name=name, started=started, start_error=error, tests=tests, page=page,
                     shape=shape, spellings=spellings, maintenance=kept)


def take_record(pack: dict[str, bytes], label: str) -> tuple[Optional[dict], bool]:
    """The pack's places record, taken out of it, and whether the step gets the Day 180 maintenance checks."""
    record = maintenance.read_record(pack.pop(PLACES_FILE, None))
    return record, label != FINAL and step_number(label) >= DAY180_FIRST_STEP


def load_results(path: Path) -> list[dict]:
    try:
        lines = path.read_text(encoding="utf-8").splitlines()
    except FileNotFoundError:
        return []
    records = []
    for line in lines:
        try:
            record = json.loads(line)
        except ValueError:
            continue
        if isinstance(record, dict):
            records.append(record)
    return records


def cost_sentence(records: list[dict]) -> str:
    """The prompts each lane took over the day, from the answers given after each step."""
    latest: dict[str, dict[str, int]] = {}
    for record in records:
        counts = record.get("prompts")
        if isinstance(counts, dict) and record.get("step") in {str(n) for n in range(1, LAST_STEP + 1)}:
            latest[record["step"]] = counts
    if not latest:
        return "Cost: not confirmed. No prompt counts were recorded after the steps."
    totals = {lane: sum(int(counts.get(lane, 0)) for counts in latest.values()) for lane in LANES}
    sentence = (f"Cost: lane A took {totals['a']} prompts and lane B {totals['b']}, "
                f"over the {len(latest)} steps with an answer.")
    missing = [str(n) for n in range(1, LAST_STEP + 1) if str(n) not in latest]
    if missing:
        sentence += f" Steps {', '.join(missing)} have no answer, so their cost is not confirmed."
    return sentence


def explain_text(label: str, line: str, text: str, lanes: list[LaneScore]) -> str:
    figures = "\n".join(row for lane in lanes for row in numbers(lane))
    report = f"Score line:\n{line}\n\nSummary:\n{text}\n\nNumbers:\n{figures}"
    return (f"# Judge, step {label}\n\n## Score line\n\n```\n{line}\n```\n\n## Summary\n\n{text}\n\n"
            f"## Numbers\n\n```\n{figures}\n```\n\n## Prompt for a read-only third chat\n\n"
            f"Paste this into a new chat. It reads both lanes and changes nothing.\n\n"
            f"```\n{EXPLAIN_PROMPT.format(label=label)}\n\n{report}\n```\n")


def judge(shop: Workshop, step_text: str, *, explain: bool = False, ask: Ask = ask_password,
          answer: Answer = ask_prompt_count, copy: bool = True) -> int:
    """Score both lanes; `copy=False` leaves the clipboard alone, for a run with nobody at the keyboard."""
    label = parse_step(step_text)
    shop = shop.for_step(label)
    for name in LANES:
        require_lane(shop, name)
    pack = load_pack(shop, label, ask=ask)
    record, day180 = take_record(pack, label)
    log.info("ℹ️ judging step %s in both lanes: each test gets a fresh copy of the app", label)
    lanes = [judge_lane(shop, name, pack, step_number(label), record=record, day180=day180) for name in LANES]
    line, text = score_line(label, lanes), summary(lanes)
    results = shop.home / "results.jsonl"
    if label == FINAL:
        text += "\n" + cost_sentence(load_results(results))

    log.info("\n%s\n\n%s\n", line, text)
    for lane in lanes:
        log.info("\n".join(numbers(lane)))
    pasted = label not in ("0", FINAL)
    if pasted and copy and copy_to_clipboard(line):
        log.info("✅ the score line is on the clipboard: paste it into the board.")
    elif not pasted:
        log.info("ℹ️ step %s is not pasted into the board, so nothing was copied.", label)

    reply = answer() if pasted else None
    record = {
        "step": label, "judged_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "score_line": line, "summary": text, "prompts": read_prompt_count(reply), "prompts_answer": reply,
        "lanes": {lane.name: asdict(lane) for lane in lanes},
    }
    append_line(results, json.dumps(record, ensure_ascii=False))
    if reply is not None and record["prompts"] is None:
        log.warning("⚠️ '%s' is not two numbers, so the prompt count is kept as text only.", reply)
    if explain:
        report = shop.home / f"judge-{label}.md"
        put_text(report, explain_text(label, line, text, lanes))
        log.info("ℹ️ the full report and a prompt for a read-only chat are in %s", report)
    return 0
