"""What the person in the room types back to lane B's question round.

Two ways, recorded in `run.json` as `answers`:

- `card`: the whole answer card whenever the agent asked anything. It is the most a room can
  give, so a score made this way is an upper bound (docs/dry-run.md, the independent re-check).
- `asked`: only the card's lines that answer a question the agent asked, as the facilitator
  guide tells a person to answer. A second model plays the person and picks the lines; it
  never writes an answer of its own, so lane B learns nothing the card does not say.
"""
from __future__ import annotations

import json
import logging
import os
import re
from dataclasses import dataclass, field
from typing import Callable, Optional

import httpx

from src.workshop.dryrun.copilot import GO_AHEAD, asks_questions, reply
from src.workshop.shop import WorkshopError

log = logging.getLogger("workshop")

CARD, ASKED = "card", "asked"
MODES = (CARD, ASKED)
#: An Anthropic-shape Messages endpoint; the facilitator points it elsewhere with the variable.
PICKER_URL = os.environ.get("DRYRUN_PICKER_URL", "http://127.0.0.1:8000/v1/messages")
PICKER_MODEL = os.environ.get("DRYRUN_PICKER_MODEL", "claude-haiku-5-5")
PICKER_TIMEOUT_S = 120.0
_picker_client: Optional[httpx.Client] = None
BUILD = "Con estas respuestas, construye."
#: What the person says when the card holds no answer to what was asked.
NOT_DECIDED = "Eso no está decidido: elige lo razonable y construye."
_BULLET = re.compile(r"^- ", re.M)
_NUMBERS = re.compile(r"\[[\d,\s]*\]")
PICK_INSTRUCTIONS = (
    "You play a volunteer at a community tool library answering a coding agent's questions. "
    "Below are the agent's last message and the volunteer's answer card, as numbered lines. "
    "Return only a JSON list of the numbers of the card lines that answer a question the agent "
    "asked, such as [2, 4], or [] when none does. Pick a line only if it answers something the "
    "agent asked; never pick a line for a question that was not asked."
)

Picker = Callable[[str, list[str]], list[int]]


@dataclass
class Reply:
    """The text sent back, and which of the card's lines it carries (1-based; empty for the go-ahead)."""

    text: str
    lines: list[int] = field(default_factory=list)


def card_lines(card: str) -> list[str]:
    """The card's answer lines: each top-level `- ` bullet with any lines that continue it."""
    body = card.split("\n", 1)[1] if card.lstrip().startswith("#") else card
    return [f"- {part.strip()}" for part in _BULLET.split(body) if part.strip()]


def _picker() -> httpx.Client:
    """One client for every question of a run, so the picker costs one connection, not one per question."""
    global _picker_client
    if _picker_client is None:
        _picker_client = httpx.Client(timeout=PICKER_TIMEOUT_S)
    return _picker_client


def ask_picker(message: str, lines: list[str]) -> list[int]:
    """Which card lines answer the agent's questions, from the picker model."""
    numbered = "\n".join(f"{number}. {line[2:]}" for number, line in enumerate(lines, 1))
    content = f"{PICK_INSTRUCTIONS}\n\nAGENT MESSAGE:\n{message}\n\nANSWER CARD:\n{numbered}"
    body = {"model": PICKER_MODEL, "max_tokens": 200, "messages": [{"role": "user", "content": content}]}
    headers = {"x-api-key": os.environ.get("DRYRUN_PICKER_KEY", "local-dummy"), "anthropic-version": "2023-06-01"}
    try:
        answer = _picker().post(PICKER_URL, json=body, headers=headers)
        answer.raise_for_status()
        text = "".join(block.get("text", "") for block in answer.json().get("content", []))
    except (httpx.HTTPError, ValueError) as exc:
        raise WorkshopError(f"the answer picker at {PICKER_URL} did not answer ({exc}).") from exc
    found = _NUMBERS.search(text)
    if found is None:
        raise WorkshopError(f"the answer picker gave no list of line numbers: {text[:200]!r}")
    return json.loads(found.group(0))


def answer(mode: str, message: str, card: str, *, picker: Picker = ask_picker) -> Reply:
    """The person's reply to the agent's last message, in the run's answer mode."""
    if not asks_questions(message):
        return Reply(GO_AHEAD)
    if mode == CARD:
        return Reply(reply(message, card), list(range(1, len(card_lines(card)) + 1)))
    lines = card_lines(card)
    # In the card's own order, once each, and only lines the card has.
    picked = sorted({number for number in picker(message, lines) if isinstance(number, int) and 1 <= number <= len(lines)})
    if not picked:
        log.info("ℹ️ the card answers none of the questions; the person says so")
        return Reply(NOT_DECIDED)
    chosen = "\n".join(lines[number - 1] for number in picked)
    return Reply(f"{chosen}\n\n{BUILD}", picked)
