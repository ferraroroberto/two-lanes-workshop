"""The decks: generated from the steps, complete in both languages, password-free and in step with the guide."""
from __future__ import annotations

import json
import re
import shutil
import struct
from pathlib import Path
from typing import Any, Iterator

import pytest

from scripts import build_deck
from scripts import vault_material as material
from src.workshop.shop import CLONE_ROOT, EXIT_NOT_CONFIRMED, run

DECK = CLONE_ROOT / "data" / "deck"
GUIDE = CLONE_ROOT / "docs" / "facilitator-guide.md"
PASSWORDS = {key: f"fixture-{key.lower()}-00" for key in material.PASSWORD_KEYS}


def _clone(tmp_path: Path) -> Path:
    clone = tmp_path / "clone"
    shutil.copytree(DECK, clone / "data" / "deck", ignore=shutil.ignore_patterns(build_deck.PASSWORDS_SCRIPT))
    shutil.copytree(CLONE_ROOT / "data" / "steps", clone / "data" / "steps")
    return clone


def _texts(value: Any) -> Iterator[dict[str, Any]]:
    """Every dictionary in slides.json that holds a text in some language."""
    if isinstance(value, dict):
        if set(value) & set(build_deck.LANGUAGES):
            yield value
        else:
            for item in value.values():
                yield from _texts(item)
    elif isinstance(value, list):
        for item in value:
            yield from _texts(item)


def test_every_text_is_written_in_both_languages() -> None:
    content = json.loads((DECK / "slides.json").read_text(encoding="utf-8"))
    for text in _texts(content):
        assert set(text) == set(build_deck.LANGUAGES) and all(text.values()), text
        if isinstance(text["es"], list):
            assert len(text["es"]) == len(text["en"]) and all(text["es"] + text["en"]), text


def test_the_committed_decks_are_fresh() -> None:
    assert build_deck.stale(CLONE_ROOT) == []


def _rounds() -> dict[str, range]:
    """The steps each round of the day works through, as the deck's source lists them."""
    content = json.loads((DECK / "slides.json").read_text(encoding="utf-8"))
    return {entry["round"]: range(entry["first"], entry["last"] + 1)
            for entry in content["slides"] if entry["kind"] == "steps"}


def _step_source(step: int) -> dict[str, Any]:
    return json.loads((CLONE_ROOT / "data" / "steps" / f"{step:02d}" / "slide.json").read_text(encoding="utf-8"))


def test_the_two_rounds_cover_every_step_once() -> None:
    rounds = _rounds()

    assert list(rounds) == ["day1", "day180"]
    assert [step for steps in rounds.values() for step in steps] == list(material.STEPS)


@pytest.mark.parametrize("language", build_deck.LANGUAGES)
def test_each_day_1_step_has_its_slides_with_the_change_request_it_ships(language: str) -> None:
    slides = build_deck.deck_slides(CLONE_ROOT, language)
    ids = [slide["id"] for slide in slides]

    for step in _rounds()["day1"]:
        source = _step_source(step)
        first = ids.index(f"step-{step:02d}")
        assert ids[first:first + 3] == [f"{kind}-{step:02d}" for kind in ("step", "password", "debrief")]
        change, password, debrief = slides[first:first + 3]
        assert change["text"] == source["change_request"][language]
        assert source["rung"]["why"][language] in [block["text"] for block in change["blocks"]]
        assert password["password"] == f"STEP_{step}"
        assert debrief["title"] == source["debrief"][language]


@pytest.mark.parametrize("language", build_deck.LANGUAGES)
def test_each_day_180_step_asks_for_the_prediction_before_the_password(language: str) -> None:
    slides = build_deck.deck_slides(CLONE_ROOT, language)
    ids = [slide["id"] for slide in slides]

    for step in _rounds()["day180"]:
        source = _step_source(step)
        first = ids.index(f"step-{step:02d}")
        assert ids[first:first + 4] == [f"{kind}-{step:02d}" for kind in ("step", "predict", "password", "debrief")]
        change, predict, password, debrief = slides[first:first + 4]
        assert change["text"] == source["change_request"][language]
        # The rung is already in lane B's aged app, so the step slide does not hand one over.
        assert source["rung"]["why"][language] not in [block["text"] for block in change["blocks"]]
        assert change["time"] < predict["time"] < password["time"] < debrief["time"]
        assert password["password"] == f"STEP_{step}"
        assert debrief["title"] == source["debrief"][language]


@pytest.mark.parametrize("language", build_deck.LANGUAGES)
def test_only_day_1_offers_a_rescue_and_only_day_180_a_reset(language: str) -> None:
    slides = build_deck.deck_slides(CLONE_ROOT, language)
    rounds = _rounds()

    def holding(command: str) -> list[str]:
        return [slide["id"] for slide in slides if command in json.dumps(slide, ensure_ascii=False)]

    # A rescue on Day 180 would put a Day 1 solution over the aged app, and Day 1's last step has no step after it.
    assert holding("rescue.bat") == [f"password-{step:02d}" for step in rounds["day1"][:-1]]
    # The first Day 180 step opens on the aged app as it was unpacked, so only the later ones reset.
    assert holding("reset.bat") == [f"step-{step:02d}" for step in rounds["day180"][1:]]


@pytest.mark.parametrize("language", build_deck.LANGUAGES)
def test_the_reveal_names_every_rung_with_what_it_catches(language: str) -> None:
    slides = {slide["id"]: slide for slide in build_deck.deck_slides(CLONE_ROOT, language)}
    names = [_step_source(step)["rung"]["name"][language] for step in material.STEPS]

    assert [bullet.split(": ")[0] for bullet in slides["reveal-rungs"]["bullets"]] == names
    assert all(bullet.split(": ", 1)[1] for bullet in slides["reveal-rungs"]["bullets"])
    assert slides["ladder"]["bullets"] == names


def test_a_changed_step_leaves_the_decks_stale_until_they_are_rebuilt(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    assert build_deck.stale(clone) == []

    slide = clone / "data" / "steps" / "03" / "slide.json"
    content = json.loads(slide.read_text(encoding="utf-8"))
    content["change_request"]["en"] = "A different request."
    slide.write_text(json.dumps(content), encoding="utf-8")
    assert build_deck.stale(clone) == ["slides_en.js"]

    build_deck.write(clone)
    assert build_deck.stale(clone) == []


def test_a_windows_checkout_with_crlf_is_not_stale(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    shell = clone / "data" / "deck" / "slideshow_es.html"
    shell.write_bytes(shell.read_text(encoding="utf-8").replace("\n", "\r\n").encode("utf-8"))

    assert build_deck.stale(clone) == []


def test_passwords_go_only_into_the_ignored_script(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    clone = _clone(tmp_path)
    source = tmp_path / "passwords.env"
    source.write_text("".join(f"{key}={value}\n" for key, value in PASSWORDS.items()), encoding="utf-8")
    monkeypatch.setenv(material.PASSWORDS_VAR, str(source))

    assert build_deck.write_passwords(clone) == 0

    script = (clone / "data" / "deck" / build_deck.PASSWORDS_SCRIPT).read_text(encoding="utf-8")
    assert [key for key, value in PASSWORDS.items() if value not in script] == ["FACILITATOR"]
    # A rebuild with the script in place still puts no password in a committed file.
    build_deck.write(clone)
    committed = [path for path in (clone / "data" / "deck").iterdir()
                 if path.is_file() and path.name != build_deck.PASSWORDS_SCRIPT]
    assert [path.name for path in committed
            if any(value in path.read_text(encoding="utf-8") for value in PASSWORDS.values())] == []


def test_without_a_passwords_file_it_is_not_confirmed(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    clone = _clone(tmp_path)
    monkeypatch.setenv(material.PASSWORDS_VAR, str(tmp_path / "nowhere.env"))

    assert build_deck.write_passwords(clone) == EXIT_NOT_CONFIRMED
    assert not (clone / "data" / "deck" / build_deck.PASSWORDS_SCRIPT).exists()


def test_the_local_deck_files_are_git_ignored() -> None:
    for name in (f"data/deck/{build_deck.PASSWORDS_SCRIPT}", "data/deck/assets/scoreboard-qr.png"):
        assert run(["git", "-C", str(CLONE_ROOT), "check-ignore", "-q", name], timeout=30).returncode == 0, name


@pytest.mark.parametrize("shell", ["slideshow.html", "slideshow_es.html"])
def test_each_shell_loads_only_files_beside_it(shell: str) -> None:
    html = (DECK / shell).read_text(encoding="utf-8")
    loaded = re.findall(r'(?:src|href)="([^"]+)"', html)

    assert loaded and [name for name in loaded
                       if name != build_deck.PASSWORDS_SCRIPT and not (DECK / name).is_file()] == []


def test_every_illustration_slot_is_documented() -> None:
    named = {slide["image"] for slide in build_deck.deck_slides(CLONE_ROOT, "en") if "image" in slide}
    listed = set(re.findall(r"^\| `([\w-]+\.png)` \|", GUIDE.read_text(encoding="utf-8"), re.MULTILINE))

    assert named == listed


def _png_size(path: Path) -> tuple[int, int]:
    header = path.read_bytes()[:24]
    assert header[:8] == bytes([137, 80, 78, 71, 13, 10, 26, 10]), f"{path.name} is not a PNG"
    return struct.unpack(">II", header[16:24])


def test_every_scene_image_is_a_16_9_png_and_its_slide_is_wide_in_both_decks() -> None:
    scenes = {f"step-0{number}.png" for number in range(1, 8)} | {"fast-forward.png"}
    for language in build_deck.LANGUAGES:
        slides = build_deck.deck_slides(CLONE_ROOT, language)
        assert {slide["image"] for slide in slides if slide.get("wide")} == scenes
        assert [slide["id"] for slide in slides if slide.get("image") in scenes and not slide.get("wide")] == []
    assert {name: _png_size(DECK / "assets" / name) for name in scenes} == {name: (3840, 2160) for name in scenes}


def test_every_slide_falls_in_its_block_of_the_run_of_show() -> None:
    rows = re.findall(r"^\| (\d\d:\d\d)–(\d\d:\d\d) \| (\d+)(?:–(\d+))? \|",
                      GUIDE.read_text(encoding="utf-8"), re.MULTILINE)
    blocks = [(start, end, int(first), int(last or first)) for start, end, first, last in rows]
    slides = build_deck.deck_slides(CLONE_ROOT, "en")

    assert [row[0] for row in blocks[1:]] == [row[1] for row in blocks[:-1]], "the run of show has a gap"
    assert blocks[-1][3] == len(slides)
    for number, slide in enumerate(slides, start=1):
        inside = [block for block in blocks if block[2] <= number <= block[3]]
        assert len(inside) == 1 and inside[0][0] <= slide["time"] < inside[0][1], (number, slide["id"], slide["time"])
