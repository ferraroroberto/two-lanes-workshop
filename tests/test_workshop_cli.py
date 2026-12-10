"""The command line and its wrappers, and what a wrong vault password does."""
from __future__ import annotations

import getpass
import json
import re
from pathlib import Path

import pytest
import pyzipper

from src.workshop import __main__ as cli
from src.workshop.shop import CLONE_ROOT, Workshop

WRAPPERS = ("rung", "rescue", "bug")


@pytest.fixture
def shop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    built = Workshop(clone=tmp_path / "clone", home=tmp_path / "two-lanes")
    (built.lane("b") / ".git").mkdir(parents=True)
    vault = built.clone / "vault"
    vault.mkdir(parents=True)
    with pyzipper.AESZipFile(vault / "rescue-04.zip", "w", encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(b"right")
        archive.writestr("app/main.py", "pass\n")
    monkeypatch.setattr(cli, "default_workshop", lambda: built)
    return built


def test_a_wrong_password_fails_plainly_and_is_not_stored(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(getpass, "getpass", lambda prompt: "guess")
    shop.keys.write_text(json.dumps({"judge-03.zip": "stale"}), encoding="utf-8")

    assert cli.main(["rescue", "4"]) == 1

    shown = capsys.readouterr().out
    assert "that password does not open rescue-04.zip" in shown
    assert "guess" not in shown and "stale" not in shown
    assert json.loads(shop.keys.read_text(encoding="utf-8")) == {"judge-03.zip": "stale"}
    assert not (shop.lane("b") / "app").exists()


@pytest.mark.parametrize("command", cli.NOT_BUILT)
def test_a_command_not_built_yet_is_registered_and_never_passes(command: str) -> None:
    assert cli.main([command, "3", "--explain"]) == 3


def test_each_wrapper_is_one_line_that_calls_its_command() -> None:
    for command in WRAPPERS:
        lines = (CLONE_ROOT / f"{command}.bat").read_text(encoding="utf-8").splitlines()
        assert lines == [f'@setlocal & cd /d "%~dp0" & ".venv\\Scripts\\python.exe" -m src.workshop {command} %*']


def test_every_command_a_wrapper_names_is_registered() -> None:
    for wrapper in CLONE_ROOT.glob("*.bat"):
        command = re.search(r"-m src\.workshop (\w+)", wrapper.read_text(encoding="utf-8"))
        assert command, f"{wrapper.name} calls no command"
        with pytest.raises(SystemExit) as stop:
            cli.build_parser().parse_args([command[1], "--help"])
        assert stop.value.code == 0
