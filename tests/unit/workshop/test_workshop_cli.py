"""The command line and its wrappers, and what a wrong vault password does."""
from __future__ import annotations

import ast
import getpass
import json
import re
from pathlib import Path

import pytest
import pyzipper

from src.workshop import __main__ as cli
from src.workshop import selfcheck
from src.workshop.shop import CLONE_ROOT, Workshop, run

WRAPPERS = ("open", "reset", "rung", "rescue", "bug")
#: Every .bat a participant types.
WRAPPER_FILES = (CLONE_ROOT / "setup.bat", *sorted((CLONE_ROOT / "scripts").glob("*.bat")))


@pytest.fixture
def shop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    built = Workshop(clone=tmp_path / "clone", home=tmp_path / "two-lanes", keep=tmp_path / "keep")
    (built.lane("b") / ".git").mkdir(parents=True)
    vault = built.clone / "data" / "vault"
    vault.mkdir(parents=True)
    with pyzipper.AESZipFile(vault / "rescue-03.zip", "w", encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(b"right")
        archive.writestr("app/main.py", "pass\n")
    monkeypatch.setattr(cli, "default_workshop", lambda: built)
    return built


def test_a_wrong_password_fails_plainly_and_is_not_stored(
    shop: Workshop, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    monkeypatch.setattr(getpass, "getpass", lambda prompt: "guess")
    shop.keys.parent.mkdir(parents=True)
    shop.keys.write_text(json.dumps({"judge-02.zip": "stale"}), encoding="utf-8")

    assert cli.main(["rescue", "3"]) == 1

    shown = capsys.readouterr().out
    assert "that password does not open rescue-03.zip" in shown
    assert "guess" not in shown and "stale" not in shown
    assert json.loads(shop.keys.read_text(encoding="utf-8")) == {"judge-02.zip": "stale"}
    assert not (shop.lane("b") / "app").exists()


def test_each_wrapper_is_one_line_that_calls_its_command() -> None:
    for command in WRAPPERS:
        lines = (CLONE_ROOT / "scripts" / f"{command}.bat").read_text(encoding="utf-8").splitlines()
        assert lines == [f'@setlocal & cd /d "%~dp0.." & ".venv\\Scripts\\python.exe" -m src.workshop {command} %*']


def test_every_command_a_wrapper_names_is_registered() -> None:
    for wrapper in WRAPPER_FILES:
        command = re.search(r"-m src\.workshop (\w+)", wrapper.read_text(encoding="utf-8"))
        assert command, f"{wrapper.name} calls no command"
        with pytest.raises(SystemExit) as stop:
            cli.build_parser().parse_args([command[1], "--help"])
        assert stop.value.code == 0


#: What a participant types from. PowerShell runs nothing from the current folder without `.\\`.
TYPED_FROM = ("docs/prework.md", "docs/prework-email.md", "docs/facilitator-guide.md",
              "data/steps/rounds/day1.md", "data/steps/rounds/day180.md",
              "data/deck/slides.json", "data/deck/slides_en.js", "data/deck/slides_es.js")


@pytest.mark.parametrize("name", TYPED_FROM)
def test_every_command_a_participant_types_runs_in_powershell(name: str) -> None:
    text = (CLONE_ROOT / name).read_text(encoding="utf-8")
    wrappers = "|".join(path.stem for path in WRAPPER_FILES)

    assert re.findall(rf"(?<!\\)\b(?:{wrappers})\.bat", text) == []
    assert re.search(rf"\.\\+(?:scripts\\+)?(?:{wrappers})\.bat", text)


def test_every_command_a_message_names_runs_in_powershell() -> None:
    bare = re.compile(rf"(?<!\\)\b(?:{'|'.join(path.stem for path in WRAPPER_FILES)})\.bat")
    found = []
    for source in (CLONE_ROOT / "src" / "workshop").glob("*.py"):
        tree = ast.parse(source.read_text(encoding="utf-8"))
        docstrings = {id(node.value) for node in ast.walk(tree) if isinstance(node, ast.Expr)}
        found += [f"{source.name}:{node.lineno}" for node in ast.walk(tree)
                  if isinstance(node, ast.Constant) and isinstance(node.value, str)
                  and id(node) not in docstrings and bare.search(node.value)]

    assert found == []


def test_the_readme_quick_start_runs_in_powershell() -> None:
    readme = (CLONE_ROOT / "README.md").read_text(encoding="utf-8")
    quick_start = readme.split("## Participant quick start")[1].split("\n## ")[0]
    wrappers = "|".join(path.stem for path in WRAPPER_FILES)

    assert re.findall(rf"(?<!\\)\b(?:{wrappers})\.bat", quick_start) == []
    assert ".\\setup.bat" in quick_start and ".\\scripts\\open.bat day1" in quick_start


@pytest.mark.parametrize("name", ["docs/prework.md", "docs/facilitator-guide.md", "docs/lanes.md",
                                  "data/deck/slides.json", "src/workshop/rounds.py"])
def test_the_guides_say_how_to_trust_a_folder_that_does_not_ask(name: str) -> None:
    text = (CLONE_ROOT / name).read_text(encoding="utf-8")

    assert "Restricted Mode" in text and "Trust" in text


MODEL = "MAI Code 2 Flash"


def test_the_model_is_named_as_vs_code_lists_it() -> None:
    tracked = run(["git", "ls-files", "*.md", "*.json", "*.js", "*.py", "*.html"], timeout=60,
                  cwd=CLONE_ROOT).stdout.splitlines()
    old_name = "Code " + "Flash 2"

    assert "data/deck/slides.json" in tracked
    assert [name for name in tracked if old_name in (CLONE_ROOT / name).read_text(encoding="utf-8")] == []
    assert MODEL in (CLONE_ROOT / "docs" / "dry-run.md").read_text(encoding="utf-8")


def test_whoever_picks_the_model_is_warned_about_its_neighbour() -> None:
    deck = json.loads((CLONE_ROOT / "data" / "deck" / "slides.json").read_text(encoding="utf-8"))
    setup = next(slide for slide in deck["slides"] if slide.get("id") == "setup")
    guide = (CLONE_ROOT / "docs" / "facilitator-guide.md").read_text(encoding="utf-8")
    question = next(texts for name, *texts in selfcheck.QUESTIONS if name == "Model visible")
    picks = [*(" ".join(setup["bullets"][language]) for language in ("es", "en")), *question,
             guide.split("### Setup")[1].split("\n### ")[0]]

    for text in picks:
        assert MODEL in text and re.search(r"MAI Code 2(?! Flash)", text)


def test_git_ignores_a_root_env_file() -> None:
    rules = (CLONE_ROOT / ".gitignore").read_text(encoding="utf-8").splitlines()

    assert "/.env" in rules
