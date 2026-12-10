"""Setup, rung and rescue on a throwaway clone and user folder, with real git."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest
import pyzipper

from src.workshop import setup_command
from src.workshop.lanes import git
from src.workshop.rescue import rescue
from src.workshop.rung import copy_rung
from src.workshop.shop import CLONE_ROOT, Workshop, WorkshopError
from src.workshop.writes import put_text

PASSWORD = "slide-three"
# Kept before the fixture replaces it, so no other test can open a window.
OPEN_LANES = setup_command.open_lanes
CHECKPOINT = {"app/main.py": b"# checkpoint\n", "docs/layout.md": b"# Layout\n"}


@pytest.fixture
def shop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    # The machine's own git identity and hooks stay out of the test.
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    clone = tmp_path / "clone"
    shutil.copytree(CLONE_ROOT / "starter", clone / "starter", ignore=shutil.ignore_patterns("__pycache__"))
    # Installing packages is pip's job; what setup does with the lanes is under test.
    monkeypatch.setattr(setup_command, "ensure_venv", lambda venv, requirements: None)
    monkeypatch.setattr(setup_command, "open_lanes", lambda shop: pytest.fail("--no-open opened a window"))
    return Workshop(clone=clone, home=tmp_path / "user" / "two-lanes")


def _setup(shop: Workshop, force: bool = False) -> None:
    assert setup_command.setup(shop, force=force, open_windows=False) == 0


def _log(lane: Path) -> list[str]:
    return git(lane, "log", "--format=%s").split("\n")[:-1]


def _settings(shop: Workshop, name: str) -> dict:
    return json.loads((shop.lane(name) / ".vscode" / "settings.json").read_text(encoding="utf-8"))


def _vault(shop: Workshop, name: str, files: dict[str, bytes], password: str = PASSWORD) -> None:
    folder = shop.clone / "vault"
    folder.mkdir(exist_ok=True)
    with pyzipper.AESZipFile(folder / name, "w", encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(password.encode())
        for path, data in files.items():
            archive.writestr(path, data)


def _tree(folder: Path) -> dict[str, bytes]:
    return {
        p.relative_to(folder).as_posix(): p.read_bytes()
        for p in folder.rglob("*") if p.is_file() and ".git" not in p.relative_to(folder).parts
    }


def test_setup_makes_two_lanes_with_one_commit_that_differ_only_in_permissions(shop: Workshop) -> None:
    _setup(shop)

    for name in ("a", "b"):
        assert _log(shop.lane(name)) == ["starter"]
        assert git(shop.lane(name), "status", "--porcelain") == ""
        assert (shop.lane(name) / "app" / "main.py").is_file()
    a, b = _settings(shop, "a"), _settings(shop, "b")
    assert a.pop("chat.permissions.default") == "autopilot"
    assert b.pop("chat.permissions.default") == "autoApprove"
    assert a == b


def test_a_laptop_with_no_git_identity_still_gets_its_commit(shop: Workshop) -> None:
    _setup(shop)
    assert git(shop.lane("a"), "log", "--format=%an").strip() == "Two Lanes"


def test_the_persons_git_identity_wins(shop: Workshop, tmp_path: Path) -> None:
    config = ["[user]", "name = Pau", "email = pau@example.invalid"]
    (tmp_path / "gitconfig").write_text("\n".join(config), encoding="utf-8")
    _setup(shop)
    assert git(shop.lane("a"), "log", "--format=%an").strip() == "Pau"


@pytest.mark.skipif(sys.platform != "win32", reason="`code` is a .cmd file on Windows")
def test_each_lane_is_opened_in_its_own_window(shop: Workshop, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = tmp_path / "calls.txt"
    code = tmp_path / "code.cmd"
    code.write_text(f'@echo %*>>"{calls}"', encoding="utf-8")
    monkeypatch.setattr(setup_command, "find_code", lambda: str(code))

    OPEN_LANES(shop)

    lines = calls.read_text(encoding="utf-8").splitlines()
    assert [line.split()[0] for line in lines] == ["--new-window", "--new-window"]
    assert [Path(line.split(maxsplit=1)[1].strip('"')) for line in lines] == [shop.lane("a"), shop.lane("b")]


def test_setup_refuses_existing_lanes_and_force_keeps_the_old_ones(shop: Workshop) -> None:
    _setup(shop)
    (shop.lane("a") / "mine.txt").write_text("work", encoding="utf-8")

    with pytest.raises(WorkshopError, match="--force"):
        _setup(shop)
    assert (shop.lane("a") / "mine.txt").is_file()

    _setup(shop, force=True)
    assert not (shop.lane("a") / "mine.txt").exists()
    kept = list(shop.home.glob("lane-a.old-*"))
    assert [(folder / "mine.txt").read_text(encoding="utf-8") for folder in kept] == ["work"]


def test_no_write_lands_inside_the_clone_the_code_runs_from() -> None:
    target = CLONE_ROOT / "two-lanes-must-not-exist" / "file.txt"
    with pytest.raises(WorkshopError, match="inside the clone"):
        put_text(target, "x")
    assert not target.parent.exists()


def test_setup_refuses_lanes_inside_the_clone(shop: Workshop) -> None:
    with pytest.raises(WorkshopError, match="outside the clone"):
        setup_command.setup(Workshop(shop.clone, shop.clone / "two-lanes"), force=False, open_windows=False)


def test_rung_goes_to_lane_b_only_and_keeps_a_changed_file(shop: Workshop) -> None:
    rung = shop.clone / "steps" / "03" / "rung"
    (rung / ".github").mkdir(parents=True)
    (rung / ".github" / "copilot-instructions.md").write_bytes(b"template\n")
    (rung / "gate.bat").write_bytes(b"@echo gate\n")
    _setup(shop)
    lane_a = _tree(shop.lane("a"))
    mine = shop.lane("b") / ".github" / "copilot-instructions.md"
    mine.parent.mkdir()
    mine.write_bytes(b"my words\n")

    assert copy_rung(shop, 3) == 0
    assert copy_rung(shop, 3) == 0  # a second run makes no second copy

    assert mine.read_bytes() == b"my words\n"
    assert [p.name for p in sorted(mine.parent.iterdir())] == ["copilot-instructions.md", "copilot-instructions.md.new"]
    assert (mine.parent / "copilot-instructions.md.new").read_bytes() == b"template\n"
    assert (shop.lane("b") / "gate.bat").read_bytes() == b"@echo gate\n"
    assert _tree(shop.lane("a")) == lane_a


def test_rung_updates_a_file_left_as_an_earlier_rung_shipped_it(shop: Workshop) -> None:
    for step, words in ((2, b"rung two\n"), (3, b"rung three\n")):
        folder = shop.clone / "steps" / f"{step:02d}" / "rung" / ".github"
        folder.mkdir(parents=True)
        (folder / "copilot-instructions.md").write_bytes(words)
    _setup(shop)
    mine = shop.lane("b") / ".github" / "copilot-instructions.md"

    assert copy_rung(shop, 2) == 0
    mine.write_bytes(b"rung two\r\n")  # untouched, apart from the line endings git may give it
    assert copy_rung(shop, 3) == 0

    assert mine.read_bytes() == b"rung three\n"
    assert [p.name for p in mine.parent.iterdir()] == ["copilot-instructions.md"]


def test_rung_without_templates_says_so(shop: Workshop) -> None:
    with pytest.raises(WorkshopError, match="no rung templates for step 5"):
        copy_rung(shop, 5)


def test_rescue_saves_the_broken_lane_then_restores_the_checkpoint(shop: Workshop) -> None:
    _setup(shop)
    lane = shop.lane("b")
    (lane / "app" / "main.py").write_text("broken", encoding="utf-8")
    (lane / "stray.py").write_text("stray", encoding="utf-8")
    lane_a = _tree(shop.lane("a"))
    # The checkpoint's own settings, if it carries any, must not undo lane B's.
    _vault(shop, "rescue-04.zip", {**CHECKPOINT, ".vscode/settings.json": b"{}"})

    assert rescue(shop, 4, ask=lambda prompt: PASSWORD) == 0

    assert _log(lane) == ["rescue-4", "broken-before-step-4", "starter"]
    assert git(lane, "show", "HEAD~1:app/main.py") == "broken"
    assert git(lane, "show", "HEAD~1:stray.py") == "stray"
    assert git(lane, "status", "--porcelain") == ""
    assert sorted(_tree(lane)) == [".vscode/settings.json", "app/main.py", "docs/layout.md"]
    assert _settings(shop, "b")["chat.permissions.default"] == "autoApprove"
    assert _tree(shop.lane("a")) == lane_a and _log(shop.lane("a")) == ["starter"]


def test_rescue_uses_the_password_already_typed_for_the_previous_step(shop: Workshop) -> None:
    _setup(shop)
    _vault(shop, "rescue-04.zip", CHECKPOINT)
    shop.keys.write_text(json.dumps({"judge-03.zip": PASSWORD}), encoding="utf-8")

    assert rescue(shop, 4, ask=lambda prompt: pytest.fail("asked for a stored password")) == 0
    assert json.loads(shop.keys.read_text(encoding="utf-8"))["rescue-04.zip"] == PASSWORD


def test_rescue_refuses_a_zip_that_writes_outside_the_lane(shop: Workshop) -> None:
    _setup(shop)
    _vault(shop, "rescue-02.zip", {"../escaped.txt": b"x"})

    with pytest.raises(WorkshopError, match="not allowed"):
        rescue(shop, 2, ask=lambda prompt: PASSWORD)

    assert not (shop.home / "escaped.txt").exists()
    assert _log(shop.lane("b")) == ["starter"]


def test_rescue_without_a_lane_does_not_reach_for_a_repository_above_it(shop: Workshop) -> None:
    shop.lane("b").mkdir(parents=True)
    with pytest.raises(WorkshopError, match="setup.bat"):
        rescue(shop, 4, ask=lambda prompt: PASSWORD)
