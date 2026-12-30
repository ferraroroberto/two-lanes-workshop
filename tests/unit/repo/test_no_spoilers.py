"""No spoilers: with Day 1 open, nothing an agent in a sandbox can reach gives away what is sealed.

An agent opened in `day1/A` can look around its folder, walk up its parents to the participant's
folder and down every branch from there. So every file under that folder is read, and none may
be a later round, a vault zip, a judge pack, a solution or a password. A file that cannot be read
is not confirmed, and fails like a find.
"""
from __future__ import annotations

import json
import re
import shutil
from pathlib import Path

import pytest
import pyzipper

from src.workshop import rounds
from src.workshop.judge import command
from src.workshop.judge.command import judge
from src.workshop.judge.metrics import measure
from src.workshop.judge.model import LaneScore
from src.workshop.shop import CLONE_ROOT, Workshop, run
from src.workshop.vault import store_key

ROUND_PASSWORD = "canary-word-71"
JUDGE_PASSWORD = "canary-word-42"
#: Text that exists only inside the sealed material, so finding it anywhere is a leak.
CANARIES = (b"SEALED-DAY180-CANARY", b"SEALED-JUDGE-CANARY", ROUND_PASSWORD.encode(), JUDGE_PASSWORD.encode())
#: Names a later round, a vault zip, a judge pack, a solution or a password file goes by.
SPOILER_NAMES = ("day180", "day-180", ".zip", "step_0", "solution", "keys", "passwords")
#: A Day 180 step and the word "control" in one sentence, either way round, in English or Spanish.
_DAY180_STEP = r"(?:\b(?:step|paso)\s*0?[4-7]\b|steps/0[4-7]\b)"
CONTROL_NAMED = re.compile(rf"{_DAY180_STEP}[^.\n]{{0,80}}\bcontrol\b|\bcontrol\b[^.\n]{{0,80}}{_DAY180_STEP}", re.I)


def spoilers(home: Path, sandboxes: list[Path]) -> list[str]:
    """Everything reachable from the sandboxes that gives a sealed thing away, or could not be read."""
    found = []
    for sandbox in sandboxes:
        if not sandbox.resolve().is_relative_to(home.resolve()):
            found.append(f"{sandbox} is not under {home}, so what it reaches is not confirmed")
    for path in sorted(home.rglob("*")):
        shown = path.relative_to(home).as_posix()
        if any(name in path.name.lower() for name in SPOILER_NAMES):
            found.append(f"{shown}: its name gives a sealed thing away")
        if not path.is_file():
            continue
        try:
            data = path.read_bytes()
        except OSError as exc:
            found.append(f"{shown}: not confirmed, it could not be read ({exc.strerror})")
            continue
        found.extend(f"{shown}: holds {canary.decode()}" for canary in CANARIES if canary in data)
    return found


def _seal(path: Path, files: dict[str, bytes], password: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with pyzipper.AESZipFile(path, "w", encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(password.encode())
        for name, data in files.items():
            archive.writestr(name, data)


@pytest.fixture
def day1(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Workshop:
    """Day 1 open in a fresh user folder, with every sealed thing the day has waiting in the clone."""
    (tmp_path / "gitconfig").write_text("", encoding="utf-8")
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    monkeypatch.setenv("GIT_CONFIG_NOSYSTEM", "1")
    monkeypatch.setattr(rounds, "ensure_venv", lambda venv, requirements, wheels=None: None)
    clone = tmp_path / "clone"
    shutil.copytree(CLONE_ROOT / "data" / "starter", clone / "data" / "starter", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.copytree(CLONE_ROOT / "data" / "steps" / "rounds", clone / "data" / "steps" / "rounds")
    _seal(clone / "data" / "vault" / "day180.zip", {"A/.git/HEAD": b"ref: refs/heads/main\n",
                                           "A/app/main.py": CANARIES[0]}, ROUND_PASSWORD)
    _seal(clone / "data" / "vault" / "judge-01.zip", {"step_01_loans.py": CANARIES[1]}, JUDGE_PASSWORD)
    user = tmp_path / "user"
    shop = Workshop(clone=clone, home=user / "two-lanes", keep=user / "AppData" / "Local" / "two-lanes")
    shop.wheels.mkdir(parents=True)
    (shop.wheels / "fastapi-0-py3-none-any.whl").write_bytes(b"")
    assert rounds.open_round(shop, "day1", open_windows=False) == 0
    # The room has typed passwords by now: the judge's, and one for the next round.
    # security-exempt: a made-up value of this test
    store_key(shop.keys, "judge-01.zip", JUDGE_PASSWORD)
    store_key(shop.keys, "day180.zip", ROUND_PASSWORD)
    return shop.in_round("day1")


def test_nothing_sealed_is_reachable_from_a_day1_sandbox(day1: Workshop) -> None:
    sandboxes = [day1.lane("a"), day1.lane("b")]
    assert sorted(p.name for p in day1.home.iterdir()) == ["day1"]
    assert spoilers(day1.home, sandboxes) == []


def test_the_typed_passwords_are_kept_where_no_sandbox_walks_up_to(day1: Workshop) -> None:
    assert json.loads(day1.keys.read_text(encoding="utf-8")) == {"judge-01.zip": JUDGE_PASSWORD,
                                                                 "day180.zip": ROUND_PASSWORD}
    for sandbox in (day1.lane("a"), day1.lane("b")):
        parents = {sandbox, *sandbox.parents}
        assert day1.keep not in parents and day1.keys.parent not in parents
    assert not day1.keep.resolve().is_relative_to(day1.home.resolve())


def test_a_judge_run_leaves_no_spoiler_behind(day1: Workshop, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(command, "judge_lane", _empty_score)
    assert judge(day1, "1", ask=lambda prompt: JUDGE_PASSWORD, answer=lambda: None, copy=False) == 0
    assert (day1.home / "results.jsonl").is_file()
    assert spoilers(day1.home, [day1.lane("a"), day1.lane("b")]) == []


@pytest.mark.parametrize("planted", ["day1/A/notes/day180/app.py", "day1/GUIDE.zip", "keys.json",
                                     "day1/B/tests/step_01_loans.py", "day180/A/app/main.py"])
def test_a_planted_spoiler_is_caught(day1: Workshop, planted: str) -> None:
    target = day1.home / planted
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(b"x")
    assert spoilers(day1.home, [day1.lane("a"), day1.lane("b")]) != []


def test_sealed_content_under_an_innocent_name_is_caught(day1: Workshop) -> None:
    (day1.lane("b") / "app" / "helpers.py").write_bytes(b"# " + CANARIES[0])
    assert spoilers(day1.home, [day1.lane("a"), day1.lane("b")]) == ["day1/B/app/helpers.py: holds "
                                                                     "SEALED-DAY180-CANARY"]


def _empty_score(shop: Workshop, name: str, pack: dict[str, bytes], step: int, **options: object) -> LaneScore:
    shape, spellings = measure(shop.lane(name))
    return LaneScore(name=name, started=False, start_error="not started in this test", tests=[], page=None,
                     shape=shape, spellings=spellings)


def public_files() -> list[str]:
    """Every file the public repo holds or would hold: tracked, or new and not ignored."""
    done = run(["git", "-C", str(CLONE_ROOT), "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
               timeout=60)
    assert done.returncode == 0, done.stderr
    return sorted(name for name in done.stdout.split("\0") if name and (CLONE_ROOT / name).is_file())


def control_named(text: str) -> list[str]:
    return [match.group(0) for match in CONTROL_NAMED.finditer(text)]


def test_the_public_tree_never_names_the_control_step() -> None:
    """Which Day 180 step is the control is sealed facilitator material, revealed only in the room.

    This file is left out: its examples below are made up, and hold the patterns on purpose.
    """
    # Resolved like CLONE_ROOT: pytest can be started through a link to the clone.
    this_file = Path(__file__).resolve().relative_to(CLONE_ROOT).as_posix()
    named = {name: found for name in public_files() if name != this_file
             if (found := control_named((CLONE_ROOT / name).read_bytes().decode("utf-8", errors="ignore")))}
    assert named == {}


@pytest.mark.parametrize("text", ["Step 4, the control.", "El paso 5 es el de control.",
                                  "The control is step 6.", "see data/steps/04 for the control"])
def test_a_named_control_step_is_caught(text: str) -> None:
    assert control_named(text) != []


@pytest.mark.parametrize("text", ["One Day 180 step is a control.", "Step 6: the rules change. That run is the control.",
                                  "Step 3 is the control of Day 1."])
def test_an_unnamed_control_passes(text: str) -> None:
    assert control_named(text) == []
