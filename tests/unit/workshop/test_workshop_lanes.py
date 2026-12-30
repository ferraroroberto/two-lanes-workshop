"""Setup, open, reset, rung and rescue on a throwaway clone and user folder, with real git."""
from __future__ import annotations

import json
import shutil
import sys
from pathlib import Path

import pytest
import pyzipper

from src.workshop import rounds, setup_command
from src.workshop.lanes import git
from src.workshop.rescue import rescue
from src.workshop.rung import copy_rung
from src.workshop.shop import CLONE_ROOT, Workshop, WorkshopError
from src.workshop.writes import put_text

PASSWORD = "slide-three"
ROUND_PASSWORD = "slide-day180"
# Kept before the fixture replaces it, so no other test can open a window.
OPEN_LANES = rounds.open_lanes
CHECKPOINT = {"app/main.py": b"# checkpoint\n", "docs/layout.md": b"# Layout\n"}


@pytest.fixture
def shop(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    # The machine's own git identity and hooks stay out of the test.
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    clone = tmp_path / "clone"
    shutil.copytree(CLONE_ROOT / "data" / "starter", clone / "data" / "starter", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(CLONE_ROOT / "data" / "steps" / "rounds", clone / "data" / "steps" / "rounds")
    # Installing packages is pip's job; what open does with the sandboxes is under test.
    monkeypatch.setattr(rounds, "ensure_venv", lambda venv, requirements, wheels=None: None)
    monkeypatch.setattr(rounds, "open_lanes", lambda shop: pytest.fail("--no-open opened a window"))
    built = Workshop(clone=clone, home=tmp_path / "user" / "two-lanes", keep=tmp_path / "user" / "appdata" / "two-lanes")
    built.wheels.mkdir(parents=True)
    (built.wheels / "fastapi-0-py3-none-any.whl").write_bytes(b"")
    return built


def _open(shop: Workshop, day: str = "day1", password: str = ROUND_PASSWORD) -> Workshop:
    assert rounds.open_round(shop, day, open_windows=False, ask=lambda prompt: password) == 0
    return shop.in_round(day)


def _log(lane: Path) -> list[str]:
    return git(lane, "log", "--format=%s").split("\n")[:-1]


def _settings(shop: Workshop, name: str) -> dict:
    return json.loads((shop.lane(name) / ".vscode" / "settings.json").read_text(encoding="utf-8"))


def _vault(shop: Workshop, name: str, files: dict[str, bytes], password: str = PASSWORD) -> None:
    folder = shop.clone / "data" / "vault"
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


def _aged_round(shop: Workshop, tmp_path: Path) -> dict[str, bytes]:
    """A Day 180 zip's files: two sandboxes with history, the aged commit tagged, one change after it."""
    files: dict[str, bytes] = {}
    for lane in ("A", "B"):
        folder = tmp_path / "factory" / lane
        rounds.make_sandbox(shop.clone, folder)
        (folder / "app" / "aged.py").write_text(f"# aged in lane {lane}\n", encoding="utf-8")
        git(folder, "add", "-A")
        git(folder, "commit", "-q", "-m", "six months of requests")
        git(folder, "tag", rounds.AGED_TAG)
        files.update({f"{lane}/{p.relative_to(folder).as_posix()}": p.read_bytes()
                      for p in folder.rglob("*") if p.is_file()})
    return files


def test_open_day1_makes_two_sandboxes_with_one_commit_that_differ_only_in_permissions(shop: Workshop) -> None:
    day1 = _open(shop)

    assert sorted(p.name for p in day1.round_folder.iterdir()) == ["A", "B", "GUIDE.md"]
    assert sorted(p.name for p in shop.home.iterdir()) == ["day1"]
    for name in ("a", "b"):
        assert _log(day1.lane(name)) == ["starter"]
        assert git(day1.lane(name), "status", "--porcelain") == ""
        assert (day1.lane(name) / "app" / "main.py").is_file()
    a, b = _settings(day1, "a"), _settings(day1, "b")
    assert a.pop("chat.permissions.default") == "autopilot"
    assert b.pop("chat.permissions.default") == "autoApprove"
    # VS Code applies that level to Local chats only; a Copilot chat, its default, reads this one.
    assert a.pop("chat.defaultConfiguration") == {"mode": "autopilot", "approvals": "allowAll"}
    assert b.pop("chat.defaultConfiguration") == {"mode": "interactive", "approvals": "allowAll"}
    assert a["terminal.integrated.env.windows"]["VIRTUAL_ENV"] == str(day1.lane("a") / ".venv")
    assert b["terminal.integrated.env.windows"]["VIRTUAL_ENV"] == str(day1.lane("b") / ".venv")
    a.pop("terminal.integrated.env.windows"), b.pop("terminal.integrated.env.windows")
    assert a == b


def test_each_sandbox_installs_its_own_environment_from_the_downloaded_packages(
        shop: Workshop, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = []
    monkeypatch.setattr(rounds, "ensure_venv", lambda venv, requirements, wheels=None: calls.append((venv, wheels)))
    day1 = _open(shop)
    assert calls == [(day1.lane("a") / ".venv", shop.wheels), (day1.lane("b") / ".venv", shop.wheels)]


def test_open_without_the_downloaded_packages_says_to_run_setup_first(shop: Workshop) -> None:
    shutil.rmtree(shop.wheels)
    with pytest.raises(WorkshopError, match="setup.bat"):
        _open(shop)
    assert not shop.home.exists()


def test_open_again_only_reopens_and_keeps_the_work(shop: Workshop) -> None:
    day1 = _open(shop)
    (day1.lane("a") / "mine.txt").write_text("work", encoding="utf-8")
    _open(shop)
    assert (day1.lane("a") / "mine.txt").read_text(encoding="utf-8") == "work"


def test_a_laptop_with_no_git_identity_still_gets_its_commit(shop: Workshop) -> None:
    day1 = _open(shop)
    assert git(day1.lane("a"), "log", "--format=%an").strip() == "Two Lanes"


def test_the_persons_git_identity_wins(shop: Workshop, tmp_path: Path) -> None:
    config = ["[user]", "name = Pau", "email = pau@example.invalid"]
    (tmp_path / "gitconfig").write_text("\n".join(config), encoding="utf-8")
    day1 = _open(shop)
    assert git(day1.lane("a"), "log", "--format=%an").strip() == "Pau"


@pytest.mark.skipif(sys.platform != "win32", reason="`code` is a .cmd file on Windows")
def test_each_lane_is_opened_in_its_own_window(shop: Workshop, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = tmp_path / "calls.txt"
    code = tmp_path / "code.cmd"
    code.write_text(f'@echo %*>>"{calls}"', encoding="utf-8")
    monkeypatch.setattr(rounds, "find_code", lambda: str(code))

    OPEN_LANES(shop)

    lines = calls.read_text(encoding="utf-8").splitlines()
    assert [line.split()[0] for line in lines] == ["--new-window", "--new-window"]
    assert [Path(line.split(maxsplit=1)[1].strip('"')) for line in lines] == [shop.lane("a"), shop.lane("b")]


def test_day180_opens_with_its_password_into_two_sandboxes_with_their_history(shop: Workshop, tmp_path: Path) -> None:
    _vault(shop, "day180.zip", _aged_round(shop, tmp_path), ROUND_PASSWORD)

    day180 = _open(shop, "day180")

    assert sorted(p.name for p in day180.round_folder.iterdir()) == ["A", "B", "GUIDE.md"]
    for name in ("a", "b"):
        assert _log(day180.lane(name)) == ["six months of requests", "starter"]
        assert git(day180.lane(name), "status", "--porcelain") == ""
        assert git(day180.lane(name), "rev-parse", "HEAD") == git(day180.lane(name), "rev-parse", f"{rounds.AGED_TAG}^{{}}")
    assert json.loads(shop.keys.read_text(encoding="utf-8")) == {"day180.zip": ROUND_PASSWORD}


def test_a_wrong_password_leaves_nothing_on_disk(shop: Workshop, tmp_path: Path) -> None:
    _vault(shop, "day180.zip", _aged_round(shop, tmp_path), ROUND_PASSWORD)
    _open(shop)

    with pytest.raises(WorkshopError, match="does not open day180.zip"):
        _open(shop, "day180", password="guess")

    assert sorted(p.name for p in shop.home.iterdir()) == ["day1"]
    assert not shop.keys.exists()


def test_a_round_zip_with_a_file_outside_its_sandboxes_is_refused_whole(shop: Workshop, tmp_path: Path) -> None:
    _vault(shop, "day180.zip", {**_aged_round(shop, tmp_path), "answers.md": b"x"}, ROUND_PASSWORD)

    with pytest.raises(WorkshopError, match="outside A/ and B/"):
        _open(shop, "day180")
    assert not shop.home.exists() or list(shop.home.iterdir()) == []


def test_reset_puts_a_day180_sandbox_back_at_its_aged_commit_and_keeps_the_work(shop: Workshop, tmp_path: Path) -> None:
    _vault(shop, "day180.zip", _aged_round(shop, tmp_path), ROUND_PASSWORD)
    day180 = _open(shop, "day180")
    lane = day180.lane("a")
    (lane / "app" / "aged.py").write_text("changed\n", encoding="utf-8")
    (lane / "new.py").write_text("new\n", encoding="utf-8")

    assert rounds.reset_lane(shop, "a") == 0

    assert (lane / "app" / "aged.py").read_text(encoding="utf-8") == "# aged in lane A\n"
    assert not (lane / "new.py").exists()
    assert (lane / ".vscode" / "settings.json").is_file()
    saved = git(lane, "branch", "--list", "before-reset-*", "--format=%(refname:short)").split()
    assert len(saved) == 1 and git(lane, "show", f"{saved[0]}:new.py") == "new\n"
    assert _log(day180.lane("b")) == ["six months of requests", "starter"]


def test_reset_without_an_aged_commit_says_so(shop: Workshop, tmp_path: Path) -> None:
    files = {name: data for name, data in _aged_round(shop, tmp_path).items() if "refs/tags" not in name}
    _vault(shop, "day180.zip", files, ROUND_PASSWORD)
    _open(shop, "day180")
    with pytest.raises(WorkshopError, match="no commit tagged day-180"):
        rounds.reset_lane(shop, "b")


def test_no_write_lands_inside_the_clone_the_code_runs_from() -> None:
    target = CLONE_ROOT / "two-lanes-must-not-exist" / "file.txt"
    with pytest.raises(WorkshopError, match="inside the clone"):
        put_text(target, "x")
    assert not target.parent.exists()


@pytest.mark.parametrize("inside", ["home", "keep"])
def test_rounds_and_passwords_are_refused_inside_the_clone(shop: Workshop, inside: str) -> None:
    within = Workshop(shop.clone, **{"home": shop.home, "keep": shop.keep, inside: shop.clone / "two-lanes"})
    with pytest.raises(WorkshopError, match="outside the clone"):
        setup_command.setup(within)
    with pytest.raises(WorkshopError, match="outside the clone"):
        rounds.open_round(within, "day1", open_windows=False)


def test_steps_pick_their_round() -> None:
    shop = Workshop(Path("clone"), Path("home"), Path("keep"))
    assert [shop.for_step(label).day for label in ("0", "1", "3", "4", "7", "final")] == [
        "day1", "day1", "day1", "day180", "day180", "day180"]


def test_rung_goes_to_lane_b_only_and_keeps_a_changed_file(shop: Workshop) -> None:
    rung = shop.clone / "data" / "steps" / "03" / "rung"
    (rung / ".github").mkdir(parents=True)
    (rung / ".github" / "copilot-instructions.md").write_bytes(b"template\n")
    (rung / "gate.bat").write_bytes(b"@echo gate\n")
    day1 = _open(shop)
    lane_a = _tree(day1.lane("a"))
    mine = day1.lane("b") / ".github" / "copilot-instructions.md"
    mine.parent.mkdir()
    mine.write_bytes(b"my words\n")

    assert copy_rung(shop, 3) == 0
    assert copy_rung(shop, 3) == 0  # a second run makes no second copy

    assert mine.read_bytes() == b"my words\n"
    assert [p.name for p in sorted(mine.parent.iterdir())] == ["copilot-instructions.md", "copilot-instructions.md.new"]
    assert (mine.parent / "copilot-instructions.md.new").read_bytes() == b"template\n"
    assert (day1.lane("b") / "gate.bat").read_bytes() == b"@echo gate\n"
    assert _tree(day1.lane("a")) == lane_a


def test_rung_updates_a_file_left_as_an_earlier_rung_shipped_it(shop: Workshop) -> None:
    for step, words in ((2, b"rung two\n"), (3, b"rung three\n")):
        folder = shop.clone / "data" / "steps" / f"{step:02d}" / "rung" / ".github"
        folder.mkdir(parents=True)
        (folder / "copilot-instructions.md").write_bytes(words)
    day1 = _open(shop)
    mine = day1.lane("b") / ".github" / "copilot-instructions.md"

    assert copy_rung(shop, 2) == 0
    mine.write_bytes(b"rung two\r\n")  # untouched, apart from the line endings git may give it
    assert copy_rung(shop, 3) == 0

    assert mine.read_bytes() == b"rung three\n"
    assert [p.name for p in mine.parent.iterdir()] == ["copilot-instructions.md"]


def test_rung_without_templates_says_so(shop: Workshop) -> None:
    with pytest.raises(WorkshopError, match="no rung templates for step 5"):
        copy_rung(shop, 5)


def test_rescue_saves_the_broken_lane_then_restores_the_checkpoint(shop: Workshop) -> None:
    day1 = _open(shop)
    lane = day1.lane("b")
    (lane / "app" / "main.py").write_text("broken", encoding="utf-8")
    (lane / "stray.py").write_text("stray", encoding="utf-8")
    lane_a = _tree(day1.lane("a"))
    # The checkpoint's own settings, if it carries any, must not undo lane B's.
    _vault(shop, "rescue-03.zip", {**CHECKPOINT, ".vscode/settings.json": b"{}"})

    assert rescue(shop, 3, ask=lambda prompt: PASSWORD) == 0

    assert _log(lane) == ["rescue-3", "broken-before-step-3", "starter"]
    assert git(lane, "show", "HEAD~1:app/main.py") == "broken"
    assert git(lane, "show", "HEAD~1:stray.py") == "stray"
    assert git(lane, "status", "--porcelain") == ""
    assert sorted(_tree(lane)) == [".vscode/settings.json", "app/main.py", "docs/layout.md"]
    assert _settings(day1, "b")["chat.permissions.default"] == "autoApprove"
    assert _tree(day1.lane("a")) == lane_a and _log(day1.lane("a")) == ["starter"]


def test_rescue_uses_the_password_already_typed_for_the_previous_step(shop: Workshop) -> None:
    _open(shop)
    _vault(shop, "rescue-03.zip", CHECKPOINT)
    put_text(shop.keys, json.dumps({"judge-02.zip": PASSWORD}))

    assert rescue(shop, 3, ask=lambda prompt: pytest.fail("asked for a stored password")) == 0
    assert json.loads(shop.keys.read_text(encoding="utf-8"))["rescue-03.zip"] == PASSWORD


def test_rescue_refuses_a_zip_that_writes_outside_the_lane(shop: Workshop) -> None:
    day1 = _open(shop)
    _vault(shop, "rescue-02.zip", {"../escaped.txt": b"x"})

    with pytest.raises(WorkshopError, match="not allowed"):
        rescue(shop, 2, ask=lambda prompt: PASSWORD)

    assert not (day1.round_folder / "escaped.txt").exists()
    assert _log(day1.lane("b")) == ["starter"]


def test_rescue_without_a_lane_does_not_reach_for_a_repository_above_it(shop: Workshop) -> None:
    shop.lane("b").mkdir(parents=True)
    with pytest.raises(WorkshopError, match=r"scripts\\open\.bat day1"):
        rescue(shop, 3, ask=lambda prompt: PASSWORD)


@pytest.mark.parametrize("step", [4, 7])
def test_day180_has_no_rescue_and_points_to_reset(shop: Workshop, step: int) -> None:
    with pytest.raises(WorkshopError, match=r"Day 180 has no rescue.*scripts\\reset\.bat b"):
        rescue(shop, step, ask=lambda prompt: pytest.fail("asked for a password"))
