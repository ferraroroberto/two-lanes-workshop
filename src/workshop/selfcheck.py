"""`workshop selfcheck`: is this laptop ready? One line per check, then READY or NOT READY.

The person submits the result file, so it carries states and fixed advice only: never a path,
a user name, a proxy address or what another program printed. Those go to the screen.
A check that cannot establish its fact is `not confirmed`, and only a run where every line is
`pass` or `confirmed by the person` is `READY`.
"""
from __future__ import annotations

import json
import logging
import os
import re
import socket
import sys
import tempfile
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, Optional

from src.workshop.lane_app import DidNotStart, LaneApp
from src.workshop.rounds import find_code, make_sandbox
from src.workshop.setup_command import MIN_PYTHON, ensure_venv
from src.workshop.shop import (
    EXIT_NOT_CONFIRMED,
    Workshop,
    WorkshopError,
    run,
    venv_python,
)
from src.workshop.writes import make_folder

log = logging.getLogger("workshop")

PASS = "pass"
FAIL = "fail"
NOT_CONFIRMED = "not confirmed"
CONFIRMED = "confirmed by the person"
READY = "READY"
NOT_READY = "NOT READY"

RESULT_FILE = "selfcheck-result.txt"
APP_PORT = 8765
PROXY_HELP = "see the proxy section of docs/prework.md"
#: Small and pure Python: enough to prove the package index answers.
PROBE_PACKAGE = "pyzipper"
COPILOT_CHAT = "github.copilot-chat"
YES = ("yes", "sí", "si")

PYTHON_CHECK = "Git and Python 3.11+"
PIP_CHECK = "pip through the proxy"
APP_CHECK = "The app runs locally"
CODE_CHECK = "VS Code and Copilot Chat"
WHEELS_CHECK = "App packages downloaded"
COMMIT_CHECK = "Lane commits (git hooks)"
REPLY_CHECK = "Lane B questions (chat.autoReply)"

#: The facts only the person can see: the line's name, then the question in Spanish and English.
QUESTIONS = (
    (
        "Model visible",
        "Abre Copilot Chat en VS Code, elige el modelo MAI Code 2 Flash (no MAI Code 2) y envía «hola». ¿Ha respondido?",
        "Open Copilot Chat in VS Code, pick the model MAI Code 2 Flash (not MAI Code 2) and send \"hola\". Did it answer?",
    ),
    (
        "Autopilot allowed",
        "Abre en VS Code la carpeta two-lanes\\day1\\A de tu carpeta de usuario (la crea .\\scripts\\open.bat day1), confía en ella "
        "y abre un chat nuevo. ¿El nivel de permisos sigue en Autopilot?",
        "In VS Code, open the folder two-lanes\\day1\\A in your user folder (.\\scripts\\open.bat day1 makes it), trust it and open "
        "a new chat. Does the permission level stay on Autopilot?",
    ),
    (
        "Premium request budget",
        "Mira el uso de Copilot (icono de Copilot en la barra de VS Code, o github.com/settings/copilot). "
        "¿Te quedan unas 30 peticiones premium?",
        "Look at your Copilot usage (the Copilot icon in VS Code's status bar, or github.com/settings/copilot). "
        "Do you have room for about 30 premium requests?",
    ),
)


@dataclass(frozen=True)
class Result:
    name: str
    state: str
    note: str = ""

    def line(self) -> str:
        return f"{self.name}: {self.state}" + (f" - {self.note}" if self.note else "")


def verdict(results: list[Result]) -> str:
    return READY if results and all(r.state in (PASS, CONFIRMED) for r in results) else NOT_READY


def check_git_and_python(shop: Workshop) -> Result:
    # The running interpreter is the one `setup.bat` picks, which `python --version` may not be.
    python = "Python " + ".".join(map(str, sys.version_info[:3]))
    try:
        done = run(["git", "--version"], timeout=60)
    except WorkshopError:
        return Result(PYTHON_CHECK, FAIL, f"Git was not found; {python}")
    if done.returncode != 0:
        return Result(PYTHON_CHECK, FAIL, f"Git did not answer; {python}")
    if sys.version_info < MIN_PYTHON:
        return Result(PYTHON_CHECK, FAIL, f"{python} is too old")
    git = re.search(r"\d+(\.\d+)+", done.stdout)
    return Result(PYTHON_CHECK, PASS, f"Git {git[0] if git else 'found'}, {python}")


def check_pip(shop: Workshop) -> Result:
    venv = shop.clone / ".venv"
    python = venv_python(venv)
    requirements = shop.clone / "requirements.txt"
    pinned = [line.strip() for line in requirements.read_text(encoding="utf-8").splitlines()
              if line.startswith(f"{PROBE_PACKAGE}==")]
    try:
        ensure_venv(venv, requirements)
        # An install with everything already there never asks the index; a download without the cache does.
        with tempfile.TemporaryDirectory() as scratch:
            done = run([str(python), "-m", "pip", "download", "-q", "--disable-pip-version-check", "--no-deps",
                        "--no-cache-dir", "--dest", scratch, *(pinned or [PROBE_PACKAGE])],
                       timeout=300, capture=False)
    except WorkshopError as exc:
        log.warning("⚠️ %s", exc)
        return Result(PIP_CHECK, FAIL, PROXY_HELP if python.is_file() else "the .venv folder could not be created")
    if done.returncode != 0:
        return Result(PIP_CHECK, FAIL, PROXY_HELP)
    return Result(PIP_CHECK, PASS)


def _port_answers(port: int) -> bool:
    with socket.socket() as probe:
        probe.settimeout(5)
        return probe.connect_ex(("127.0.0.1", port)) == 0


def check_app(shop: Workshop) -> Result:
    if _port_answers(APP_PORT):
        # Whatever is there would answer in the starter's place.
        return Result(APP_CHECK, FAIL, f"port {APP_PORT} is already in use: close that program and run this again")
    python = venv_python(shop.clone / ".venv")
    try:
        with LaneApp(shop.clone / "data" / "starter", python, port=APP_PORT) as app:
            reply = app.request("GET", "/api/tools")
    except (DidNotStart, OSError) as exc:
        log.warning("⚠️ the app did not start: %s", exc)
        return Result(APP_CHECK, FAIL, f"the app did not start on port {APP_PORT}")
    if reply.status != 200 or not isinstance(reply.data, list) or not reply.data:
        return Result(APP_CHECK, FAIL, "the app started but did not list its tools")
    return Result(APP_CHECK, PASS)


def _built_in_extensions(code: str) -> Optional[set[str]]:
    """The extensions inside VS Code itself, as `publisher.name`; None when its folder was not found.

    `code --list-extensions` leaves these out, and current VS Code ships Copilot Chat as one of them.
    """
    root = Path(code).resolve().parent.parent
    folders = [folder for folder in (root / "resources/app/extensions", *root.glob("*/resources/app/extensions"))
               if folder.is_dir()]
    if not folders:
        return None
    found = set()
    for folder in folders:
        for manifest in folder.glob("*/package.json"):
            try:
                data = json.loads(manifest.read_text(encoding="utf-8"))
                found.add(f"{data['publisher']}.{data['name']}".lower())
            except (OSError, ValueError, KeyError, TypeError):
                log.debug("unreadable manifest in %s", manifest.parent.name)
    return found


def check_vscode(shop: Workshop) -> Result:
    code = find_code()
    if code is None:
        return Result(CODE_CHECK, FAIL, "VS Code was not found")
    try:
        version = run([code, "--version"], timeout=60)
        listed = run([code, "--list-extensions"], timeout=120)
    except WorkshopError as exc:
        log.warning("⚠️ %s", exc)
        return Result(CODE_CHECK, NOT_CONFIRMED, "VS Code did not answer")
    if version.returncode != 0 or listed.returncode != 0:
        return Result(CODE_CHECK, NOT_CONFIRMED, "VS Code did not answer")
    number = (version.stdout.split() or ["?"])[0]
    if COPILOT_CHAT in (line.strip().lower() for line in listed.stdout.splitlines()):
        return Result(CODE_CHECK, PASS, f"VS Code {number}")
    built_in = _built_in_extensions(code)
    if built_in is None:
        return Result(CODE_CHECK, NOT_CONFIRMED, "could not look for Copilot Chat inside VS Code")
    if COPILOT_CHAT in built_in:
        return Result(CODE_CHECK, PASS, f"VS Code {number}")
    return Result(CODE_CHECK, FAIL, "Copilot Chat is not installed in VS Code")


def check_wheels(shop: Workshop) -> Result:
    """The packages `setup.bat` downloaded install the app without the network, as opening a round needs."""
    if not any(shop.wheels.glob("*.whl")):
        return Result(WHEELS_CHECK, FAIL, "run .\\setup.bat, with the network")
    python = venv_python(shop.clone / ".venv")
    requirements = shop.clone / "data" / "starter" / "requirements.txt"
    try:
        done = run([str(python), "-m", "pip", "install", "--dry-run", "-q", "--disable-pip-version-check",
                    "--no-index", "--find-links", str(shop.wheels), "-r", str(requirements)], timeout=300)
    except WorkshopError as exc:
        log.warning("⚠️ %s", exc)
        return Result(WHEELS_CHECK, NOT_CONFIRMED, "pip could not be run")
    if done.returncode != 0:
        log.warning("⚠️ %s", (done.stderr or done.stdout).strip())
        return Result(WHEELS_CHECK, FAIL, "some are missing: run .\\setup.bat again, with the network")
    return Result(WHEELS_CHECK, PASS)


def check_commits(shop: Workshop) -> Result:
    """Make a throwaway sandbox exactly as `scripts\\open.bat day1` does, to meet the same hooks and signing."""
    make_folder(shop.home)
    with tempfile.TemporaryDirectory(dir=shop.home, prefix=".selfcheck-") as scratch:
        try:
            make_sandbox(shop.clone, Path(scratch) / "A")
        except WorkshopError as exc:
            log.warning("⚠️ %s", exc)
            return Result(COMMIT_CHECK, FAIL, "a git hook or signing setting would stop .\\scripts\\open.bat; "
                          "see docs/prework.md")
    return Result(COMMIT_CHECK, PASS)


#: A JSON string, or a comment: VS Code settings allow comments, and a `//` inside a string is not one.
_STRING_OR_COMMENT = re.compile(r'("(?:\\.|[^"\\\n])*")|//[^\n]*|/\*.*?\*/', re.DOTALL)
_AUTO_REPLY_ON = re.compile(r'"chat\.autoReply"\s*:\s*true\b')


def check_auto_reply(shop: Workshop) -> Result:
    appdata = os.environ.get("APPDATA")
    user = Path(appdata) / "Code" / "User" if appdata else None
    if user is None or not user.is_dir():
        return Result(REPLY_CHECK, NOT_CONFIRMED, "no VS Code user settings folder: open VS Code once, then run again")
    for settings in (user / "settings.json", *user.glob("profiles/*/settings.json")):
        if not settings.is_file():
            continue
        try:
            text = settings.read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError):
            return Result(REPLY_CHECK, NOT_CONFIRMED, "your VS Code user settings could not be read")
        if _AUTO_REPLY_ON.search(_STRING_OR_COMMENT.sub(lambda m: m[1] or "", text)):
            return Result(REPLY_CHECK, FAIL, "chat.autoReply is on in your VS Code user settings: switch it off")
    return Result(REPLY_CHECK, PASS)


CHECKS: tuple[tuple[str, Callable[[Workshop], Result]], ...] = (
    (PYTHON_CHECK, check_git_and_python),
    (PIP_CHECK, check_pip),
    (APP_CHECK, check_app),
    (WHEELS_CHECK, check_wheels),
    (CODE_CHECK, check_vscode),
    (COMMIT_CHECK, check_commits),
    (REPLY_CHECK, check_auto_reply),
)


def ask(name: str, spanish: str, english: str) -> Result:
    log.info("\n%s\nES: %s\nEN: %s", name, spanish, english)
    try:
        answer = input("yes/sí o no: ")
    except (EOFError, KeyboardInterrupt):
        answer = ""
    return Result(name, CONFIRMED if answer.strip().casefold() in YES else NOT_CONFIRMED)


def _write(shop: Workshop, lines: list[str]) -> None:
    # The one file written into the clone: git-ignored, where the person finds it to submit.
    # runtime-write-exempt: a fixed git-ignored file at the clone's root, not under a code folder
    (shop.clone / RESULT_FILE).write_text("\n".join(lines) + "\n", encoding="utf-8")


def selfcheck(shop: Workshop) -> int:
    # Written first, so a run that is closed half way never leaves an older READY behind.
    _write(shop, ["The self-check did not finish.", NOT_READY])
    results = []
    for name, check in CHECKS:
        log.info("ℹ️ checking: %s", name)
        try:
            result = check(shop)
        except Exception as exc:  # a check that breaks says so in its line, never in a stack trace
            log.warning("⚠️ %s: %s", type(exc).__name__, exc)
            result = Result(name, NOT_CONFIRMED, "the check itself failed")
        log.info("%s", result.line())
        results.append(result)
    for question in QUESTIONS:
        results.append(ask(*question))

    lines = [*(result.line() for result in results), verdict(results)]
    _write(shop, lines)
    log.info("\n%s", "\n".join(lines))
    log.info("\nℹ️ Saved to %s. Send its contents as docs/prework.md says.", RESULT_FILE)
    if verdict(results) == READY:
        return 0
    return 1 if any(result.state == FAIL for result in results) else EXIT_NOT_CONFIRMED
