"""`selfcheck`: what makes a laptop READY, and each check telling the truth when it cannot pass."""
from __future__ import annotations

import builtins
import json
import os
import socket
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

import pytest

from src.workshop import selfcheck as sc
from src.workshop.shop import CLONE_ROOT, Workshop, venv_python

AUTOMATIC = [name for name, _ in sc.CHECKS]
MANUAL = [question[0] for question in sc.QUESTIONS]


@pytest.fixture
def shop(tmp_path: Path) -> Workshop:
    (tmp_path / "clone").mkdir()
    return Workshop(clone=tmp_path / "clone", home=tmp_path / "user" / "two-lanes", keep=tmp_path / "user" / "keep")


def _result_file(shop: Workshop) -> list[str]:
    return (shop.clone / sc.RESULT_FILE).read_text(encoding="utf-8").splitlines()


def _stub_checks(monkeypatch: pytest.MonkeyPatch, **states: str) -> None:
    stubs = tuple(
        (name, lambda shop, name=name: sc.Result(name, states.get(name.split()[0], sc.PASS)))
        for name in AUTOMATIC
    )
    monkeypatch.setattr(sc, "CHECKS", stubs)


def _answers(monkeypatch: pytest.MonkeyPatch, answer: Optional[str]) -> None:
    def reply(prompt: str = "") -> str:
        if answer is None:
            raise EOFError
        return answer

    monkeypatch.setattr(builtins, "input", reply)


@pytest.mark.parametrize("answer", ["yes", "Sí", " si "])
def test_every_line_passed_or_confirmed_is_ready(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, answer: str
) -> None:
    _stub_checks(monkeypatch)
    _answers(monkeypatch, answer)

    assert sc.selfcheck(shop) == 0

    assert _result_file(shop) == [
        *(f"{name}: pass" for name in AUTOMATIC),
        *(f"{name}: confirmed by the person" for name in MANUAL),
        "READY",
    ]


@pytest.mark.parametrize("answer", ["no", "", "y", "yes?", None])
def test_anything_but_yes_is_not_confirmed_and_not_ready(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, answer: Optional[str]
) -> None:
    _stub_checks(monkeypatch)
    _answers(monkeypatch, answer)

    assert sc.selfcheck(shop) == 3

    lines = _result_file(shop)
    assert lines[-4:] == [*(f"{name}: not confirmed" for name in MANUAL), "NOT READY"]


@pytest.mark.parametrize("state, code", [(sc.FAIL, 1), (sc.NOT_CONFIRMED, 3)])
def test_one_automatic_check_short_of_pass_is_not_ready(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, state: str, code: int
) -> None:
    _stub_checks(monkeypatch, pip=state)
    _answers(monkeypatch, "yes")

    assert sc.selfcheck(shop) == code
    assert _result_file(shop)[-1] == "NOT READY"


def test_a_check_that_breaks_is_a_line_not_a_stack_trace(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    def broken(shop: Workshop) -> sc.Result:
        raise PermissionError("C:/somewhere/private")

    monkeypatch.setattr(sc, "CHECKS", ((sc.APP_CHECK, broken),))
    _answers(monkeypatch, "yes")

    assert sc.selfcheck(shop) == 3

    assert _result_file(shop)[0] == "The app runs locally: not confirmed - the check itself failed"
    assert "private" not in (shop.clone / sc.RESULT_FILE).read_text(encoding="utf-8")


def test_a_run_closed_half_way_leaves_not_ready_behind(shop: Workshop, monkeypatch: pytest.MonkeyPatch) -> None:
    (shop.clone / sc.RESULT_FILE).write_text("READY\n", encoding="utf-8")

    def closed(shop: Workshop) -> sc.Result:
        raise KeyboardInterrupt

    monkeypatch.setattr(sc, "CHECKS", ((sc.APP_CHECK, closed),))
    with pytest.raises(KeyboardInterrupt):
        sc.selfcheck(shop)

    assert _result_file(shop)[-1] == "NOT READY"


def test_a_bad_package_index_fails_the_pip_line_and_points_to_the_proxy_section(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch
) -> None:
    requirements = (CLONE_ROOT / "requirements.txt").read_text(encoding="utf-8")
    (shop.clone / "requirements.txt").write_text(requirements, encoding="utf-8")
    # The machine's own pip config could name a second index that works.
    monkeypatch.setenv("PIP_CONFIG_FILE", os.devnull)
    monkeypatch.setenv("PIP_INDEX_URL", "http://127.0.0.1:9/simple")
    monkeypatch.delenv("PIP_EXTRA_INDEX_URL", raising=False)
    monkeypatch.setenv("PIP_RETRIES", "1")

    result = sc.check_pip(shop)

    assert result.line() == "pip through the proxy: fail - see the proxy section of docs/prework.md"
    assert "### Proxy section" in (CLONE_ROOT / "docs" / "prework.md").read_text(encoding="utf-8")


def test_packages_already_installed_do_not_hide_an_unreachable_index(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch
) -> None:
    (shop.clone / "requirements.txt").write_text("pyzipper==0.4.0\n", encoding="utf-8")
    venv_python(shop.clone / ".venv").parent.mkdir(parents=True)
    venv_python(shop.clone / ".venv").write_bytes(b"")
    asked = []

    def pip(args: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        asked.append(args)
        return subprocess.CompletedProcess(args, 1 if "download" in args else 0)

    monkeypatch.setattr(sc, "ensure_venv", lambda venv, requirements: None)
    monkeypatch.setattr(sc, "run", pip)

    assert sc.check_pip(shop).state == sc.FAIL
    assert "--no-cache-dir" in asked[-1] and asked[-1][-1] == "pyzipper==0.4.0"


def test_the_packages_line_fails_until_setup_has_downloaded_them(shop: Workshop) -> None:
    assert sc.check_wheels(shop).state == sc.FAIL


@pytest.mark.parametrize(("pip_exit", "state"), [(0, "pass"), (1, "fail")])
def test_the_packages_line_asks_pip_for_an_install_with_no_network(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, pip_exit: int, state: str
) -> None:
    shop.wheels.mkdir(parents=True)
    (shop.wheels / "fastapi-0-py3-none-any.whl").write_bytes(b"")
    asked = []

    def pip(args: list[str], **options: object) -> subprocess.CompletedProcess[str]:
        asked.append(args)
        return subprocess.CompletedProcess(args, pip_exit, "", "")

    monkeypatch.setattr(sc, "run", pip)

    assert sc.check_wheels(shop).state == state
    assert {"--dry-run", "--no-index"} <= set(asked[-1]) and str(shop.wheels) in asked[-1]


def _app(shop: Workshop, main: str) -> None:
    app = shop.clone / "data" / "starter" / "app"
    app.mkdir(parents=True)
    (app / "main.py").write_text(main, encoding="utf-8")


def _free_port(monkeypatch: pytest.MonkeyPatch) -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        port = probe.getsockname()[1]
    monkeypatch.setattr(sc, "APP_PORT", port)
    return port


def _port_closes(port: int) -> bool:
    # A venv's python.exe is a launcher: Windows ends the interpreter under it a moment after it.
    deadline = time.monotonic() + 15
    while sc._port_answers(port):
        if time.monotonic() > deadline:
            return False
        time.sleep(0.2)
    return True


APP = "from fastapi import FastAPI\napp = FastAPI()\n@app.get('/api/tools')\ndef tools():\n    return {}\n"


@pytest.mark.parametrize("answer, state", [("[{'id': 1}]", sc.PASS), ("[]", sc.FAIL), ("1 / 0", sc.FAIL)])
def test_the_app_check_stops_the_app_it_started(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, answer: str, state: str
) -> None:
    _app(shop, APP.replace("{}", answer))
    port = _free_port(monkeypatch)

    assert sc.check_app(shop).state == state
    assert _port_closes(port)


def test_an_interrupted_wait_still_stops_the_app(shop: Workshop, monkeypatch: pytest.MonkeyPatch) -> None:
    _app(shop, APP)
    _free_port(monkeypatch)
    started: list[subprocess.Popen] = []
    spawn = subprocess.Popen

    def remember(*args: object, **options: object) -> subprocess.Popen:
        started.append(spawn(*args, **options))
        return started[-1]

    def interrupted(self: object) -> bool:
        raise KeyboardInterrupt

    monkeypatch.setattr(subprocess, "Popen", remember)
    monkeypatch.setattr(sc.LaneApp, "_answers", interrupted)

    with pytest.raises(KeyboardInterrupt):
        sc.check_app(shop)
    assert started[0].poll() is not None


def test_a_port_already_in_use_fails_without_asking_whoever_holds_it(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch
) -> None:
    with socket.socket() as other:
        other.bind(("127.0.0.1", 0))
        other.listen()
        monkeypatch.setattr(sc, "APP_PORT", other.getsockname()[1])
        monkeypatch.setattr(sc, "LaneApp", lambda *args, **options: pytest.fail("started an app"))

        result = sc.check_app(shop)

    assert result.state == sc.FAIL and "already in use" in result.note


@pytest.mark.parametrize("hook_exit, state", [(0, sc.PASS), (1, sc.FAIL)])
def test_a_commit_hook_that_would_stop_setup_is_found(
    shop: Workshop, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, hook_exit: int, state: str
) -> None:
    hooks = tmp_path / "hooks"
    hooks.mkdir()
    (hooks / "pre-commit").write_text(f"#!/bin/sh\nexit {hook_exit}\n", encoding="utf-8", newline="\n")
    (hooks / "pre-commit").chmod(0o755)
    (tmp_path / "gitconfig").write_text(f"[core]\n\thooksPath = {hooks.as_posix()}\n", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    (shop.clone / "data" / "starter").mkdir(parents=True)
    (shop.clone / "data" / "starter" / "README.md").write_text("starter\n", encoding="utf-8")

    assert sc.check_commits(shop).state == state
    assert list(shop.home.iterdir()) == []


@pytest.mark.parametrize("settings, state", [
    (None, sc.PASS),
    ('{"chat.autoReply": false}', sc.PASS),
    ('{\n  // "chat.autoReply": true,\n  "a": "http://x"\n}', sc.PASS),
    ('{"a": "http://x", /* note */ "chat.autoReply": true,}', sc.FAIL),
])
def test_a_user_level_auto_reply_is_found(
    shop: Workshop, tmp_path: Path, monkeypatch: pytest.MonkeyPatch, settings: Optional[str], state: str
) -> None:
    user = tmp_path / "appdata" / "Code" / "User"
    user.mkdir(parents=True)
    if settings is not None:
        (user / "settings.json").write_text(settings, encoding="utf-8")
    monkeypatch.setenv("APPDATA", str(tmp_path / "appdata"))

    assert sc.check_auto_reply(shop).state == state


def test_a_laptop_where_vs_code_never_opened_is_not_confirmed(
    shop: Workshop, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("APPDATA", str(tmp_path / "nothing"))

    assert sc.check_auto_reply(shop).state == sc.NOT_CONFIRMED


@pytest.mark.parametrize("listed, built_in, state", [
    ("GitHub.copilot-chat\n", None, sc.PASS),
    ("", "copilot-chat", sc.PASS),
    ("", "other", sc.FAIL),
    ("", None, sc.NOT_CONFIRMED),
])
def test_copilot_chat_is_found_listed_or_built_in(
    shop: Workshop, tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
    listed: str, built_in: Optional[str], state: str
) -> None:
    root = tmp_path / "vscode"
    (root / "bin").mkdir(parents=True)
    if built_in:
        extension = root / "abc123" / "resources" / "app" / "extensions" / "copilot"
        extension.mkdir(parents=True)
        (extension / "package.json").write_text(
            json.dumps({"publisher": "GitHub", "name": built_in}), encoding="utf-8")
    monkeypatch.setattr(sc, "find_code", lambda: str(root / "bin" / "code.cmd"))
    monkeypatch.setattr(sc, "run", lambda args, **options: subprocess.CompletedProcess(
        args, 0, stdout=listed if "--list-extensions" in args else "1.137.0\n"))

    assert sc.check_vscode(shop).state == state


def test_no_vs_code_is_a_fail(shop: Workshop, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sc, "find_code", lambda: None)

    assert sc.check_vscode(shop).state == sc.FAIL


def test_the_wrapper_runs_the_command_and_says_so_when_python_is_missing() -> None:
    wrapper = (CLONE_ROOT / "scripts/selfcheck.bat").read_text(encoding="utf-8")

    assert "%PY% -m src.workshop selfcheck" in wrapper
    assert f"> {sc.RESULT_FILE}" in wrapper and "NOT READY" in wrapper


def test_the_email_asks_for_the_same_things_in_both_languages() -> None:
    spanish, english = (CLONE_ROOT / "docs" / "prework-email.md").read_text(encoding="utf-8").split("## English")

    for text in (spanish, english):
        for part in ("git clone https://github.com/ferraroroberto/two-lanes-workshop", "scripts\\selfcheck.bat",
                     "<SUBMISSION-LINK>", "20"):
            assert part in text


@pytest.mark.skipif(sys.platform != "win32", reason="the wrapper is a Windows batch file")
def test_without_a_usable_python_the_wrapper_still_writes_not_ready(tmp_path: Path) -> None:
    (tmp_path / "scripts").mkdir()
    (tmp_path / "scripts/selfcheck.bat").write_bytes((CLONE_ROOT / "scripts/selfcheck.bat").read_bytes())
    system = Path(os.environ["SystemRoot"]) / "System32"
    done = subprocess.run(
        [str(system / "cmd.exe"), "/c", str(tmp_path / "scripts/selfcheck.bat")],
        env={"SystemRoot": os.environ["SystemRoot"], "PATH": str(tmp_path)}, cwd=tmp_path,
        stdin=subprocess.DEVNULL, capture_output=True, timeout=60, check=False,
        creationflags=subprocess.CREATE_NO_WINDOW,
    )

    assert done.returncode == 1
    assert (tmp_path / sc.RESULT_FILE).read_text(encoding="utf-8").splitlines() == [
        "Git and Python 3.11+: fail - Python 3.11 or newer was not found", "NOT READY"]
