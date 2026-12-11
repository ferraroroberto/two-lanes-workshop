"""One Copilot CLI call: the command line, an isolated profile, and what the call reports back.

Every call runs in the foreground with a timeout; its output goes to files in the run folder.
"""
from __future__ import annotations

import json
import os
import subprocess
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from src.workshop.dryrun.records import open_record
from src.workshop.lanes import FALLBACK_IDENTITY
from src.workshop.shop import NO_WINDOW, WorkshopError

#: The model both lanes use, pinned by the probe recorded in docs/dry-run.md.
MODEL_ID = "mai-code-2-flash"
#: Premium requests per model call for MODEL_ID, measured by the same probe.
MULTIPLIER = 1.0
#: Lane B's reply when its first call asked nothing: the person lets it carry on.
GO_AHEAD = "Adelante, construye."
#: Errors that mean the call could not reach the model, or lost it mid-session, so trying once more is fair.
NETWORK_ERRORS = ("could not connect", "failed to load models", "econnreset", "etimedout", "enotfound",
                  "network error", "socket hang up", "credential authority error", "token lookup timed out")
UNKNOWN = "unknown"

#: The usage file's session totals, by the name the run records them under.
USAGE_FIELDS = {"requests": "totalUserRequests", "premium_requests": "totalPremiumRequestCost",
                "nano_aiu": "totalNanoAiu"}


@dataclass(frozen=True)
class Prompt:
    """What one call sends, and into which session."""

    text: str
    session: str
    resume: bool
    autopilot: bool


@dataclass
class Call:
    """What one call came back with. Usage figures are the session's totals so far, as the CLI reports them."""

    name: str
    session_sent: str
    session_reported: Optional[str]
    seconds: float
    exit_code: Optional[int]
    timed_out: bool
    usage: dict[str, object] = field(default_factory=dict)
    #: The attempt this call repeated after a network error, as recorded.
    retry_of: Optional[dict[str, object]] = None


def command(prompt: Prompt, *, model: str, share: Path, usage: Path) -> list[str]:
    """The command line. Lane A runs on autopilot; lane B may not use the question form, so it asks in text."""
    # One argument: as its own, a prompt that starts with "-" (a card line) is read as an unknown flag.
    args = ["copilot", f"--prompt={prompt.text}", "--model", model, "--yolo", "--no-auto-update",
            "--output-format", "json", "--share", str(share), "--usage-output-file", str(usage)]
    args += ["--resume", prompt.session] if prompt.resume else ["--session-id", prompt.session]
    args.append("--autopilot" if prompt.autopilot else "--no-ask-user")
    return args


def isolated_env(profile: Path, venv: Path) -> dict[str, str]:
    """The environment for a call: a profile of its own, and the lanes' Python first on the PATH.

    Without its own profile the CLI would load the facilitator's personal skills and instructions,
    which no participant has. Sign-in is kept by the operating system, so it still works.
    """
    env = dict(os.environ)
    env.update(HOME=str(profile), USERPROFILE=str(profile), COPILOT_HOME=str(profile / ".copilot"),
               COPILOT_AUTO_UPDATE="false", VIRTUAL_ENV=str(venv),
               PATH=f"{venv / 'Scripts'}{os.pathsep}{venv / 'bin'}{os.pathsep}{env.get('PATH', '')}")
    # With HOME moved, git no longer sees the facilitator's identity, and an agent's commit would fail.
    env.update(GIT_AUTHOR_NAME=FALLBACK_IDENTITY["user.name"], GIT_AUTHOR_EMAIL=FALLBACK_IDENTITY["user.email"],
               GIT_COMMITTER_NAME=FALLBACK_IDENTITY["user.name"], GIT_COMMITTER_EMAIL=FALLBACK_IDENTITY["user.email"])
    return env


def reported_session(events: Path) -> Optional[str]:
    """The session id the CLI says it ran, from its last `result` event."""
    found = None
    try:
        lines = events.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return None
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "result" and event.get("sessionId"):
            found = str(event["sessionId"])
    return found


def last_message(events: Path) -> str:
    """The text of the agent's last message in the call, or "" when it said nothing."""
    text = ""
    try:
        lines = events.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return text
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "assistant.message":
            content = (event.get("data") or {}).get("content")
            if isinstance(content, str) and content.strip():
                text = content
    return text


def asks_questions(message: str) -> bool:
    """Whether a message puts a question to the person, in Spanish or English punctuation."""
    return "¿" in message or any(line.rstrip().endswith("?") for line in message.splitlines())


def reply(message: str, card: str) -> str:
    """What the person types back: the step's answer card when asked, otherwise a go-ahead.

    In the room the person reads the answers off the card; they never volunteer it unasked.
    """
    if not asks_questions(message):
        return GO_AHEAD
    return f"{card.strip()}\n\nCon estas respuestas, construye."


def network_error(done: Call, folder: Path) -> Optional[str]:
    """The stderr line or session error showing that a failed call lost the model, or None."""
    if done.timed_out or done.exit_code in (0, None):
        return None
    try:
        lines = (folder / f"{done.name}.stderr.txt").read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        lines = []
    lines += session_errors(folder / f"{done.name}.events.jsonl")
    return next((line.strip() for line in lines if any(mark in line.lower() for mark in NETWORK_ERRORS)), None)


def session_errors(events: Path) -> list[str]:
    """The messages of the call's `session.error` events: a session cut short exits with only these."""
    try:
        lines = events.read_text(encoding="utf-8", errors="replace").splitlines()
    except FileNotFoundError:
        return []
    found = []
    for line in lines:
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and event.get("type") == "session.error":
            found.append(str((event.get("data") or {}).get("message", "")))
    return found


def read_usage(path: Path) -> dict[str, object]:
    """The session totals from the usage file; any figure it does not hold is `unknown`, never 0."""
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (FileNotFoundError, ValueError):
        data = {}
    if not isinstance(data, dict):
        data = {}
    usage: dict[str, object] = {}
    for name, key in USAGE_FIELDS.items():
        value = data.get(key)
        usage[name] = value if isinstance(value, (int, float)) and not isinstance(value, bool) else UNKNOWN
    return usage


def call(prompt: Prompt, *, name: str, lane: Path, folder: Path, env: dict[str, str], model: str,
         timeout: float) -> Call:
    """Run one call to the end, or to its timeout, and read what it reported."""
    share, usage, events = folder / f"{name}.md", folder / f"{name}.usage.json", folder / f"{name}.events.jsonl"
    args = command(prompt, model=model, share=share, usage=usage)
    started = time.monotonic()
    exit_code: Optional[int] = None
    timed_out = False
    with open_record(events) as out, open_record(folder / f"{name}.stderr.txt") as err:
        try:
            done = subprocess.run(args, cwd=lane, env=env, stdin=subprocess.DEVNULL, stdout=out, stderr=err,
                                  creationflags=NO_WINDOW, timeout=timeout, check=False)
            exit_code = done.returncode
        except subprocess.TimeoutExpired:
            timed_out = True
        except FileNotFoundError as exc:
            raise WorkshopError("the Copilot CLI (`copilot`) was not found on the PATH.") from exc
    return Call(name=name, session_sent=prompt.session, session_reported=reported_session(events),
                seconds=round(time.monotonic() - started, 1), exit_code=exit_code, timed_out=timed_out,
                usage=read_usage(usage))
