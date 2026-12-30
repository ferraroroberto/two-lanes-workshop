"""The vault build and its check, on a made-up source and made-up passwords.

The real zips are proven by the gate's vault stage; these hold the checks themselves to account.
"""
from __future__ import annotations

import json
import logging
import re
from pathlib import Path

import pytest

from scripts import build_vault, vault_check
from scripts import vault_material as material
from src.workshop.shop import CLONE_ROOT, Workshop, WorkshopError
from src.workshop.vault import WrongPassword, read_vault

PASSWORDS = {key: f"fixture-{key.lower()}-00" for key in material.PASSWORD_KEYS}


#: A git object holds any byte, CRLF included, and the aged sandboxes must reach the room unchanged.
GIT_OBJECT = b"x\x01\r\nbinary\r\n"


def _source() -> dict[str, bytes]:
    """The shape of facilitator/source: a solution and a test per step, the hidden suite and the Day 180 round."""
    files = {f"judge/step_{step:02d}_x.py": b"def test_x(api):\n    pass\n" for step in material.STEPS}
    files.update({f"solution-{step:02d}/app/main.py": f"STEP = {step}\n".encode() for step in material.STEPS})
    files["backlog/backlog_01_a.py"] = b"def test_old(api):\n    pass\n"
    files["backlog/backlog_02_b.py"] = b'RETIRES = {"backlog_01_a.py::test_old": None}\n\n\ndef test_new(api):\n    pass\n'
    files["backlog/reference/app/main.py"] = b"REFERENCE = True\n"
    for step in range(4, 8):
        files[f"day180/places-{step:02d}.json"] = b'{"replaced": [], "lanes": {"a": {"places": []}}}'
    files["day180/freeze.json"] = b'{"run": "f9", "request": 2, "passing": {"a": ["backlog_02_b.py::test_new"]}}'
    for lane in ("A", "B"):
        files[f"day180/{lane}/.git/HEAD"] = b"ref: refs/heads/main\n"
        files[f"day180/{lane}/.git/objects/ab/cdef"] = GIT_OBJECT
        files[f"day180/{lane}/app/main.py"] = f"LANE = {lane!r}\n".encode()
    return files


def _clone(tmp_path: Path) -> Path:
    clone = tmp_path / "clone"
    for step in material.STEPS:
        rung = clone / "data" / "steps" / f"{step:02d}" / "rung"
        rung.mkdir(parents=True)
        (rung / f"rung-{step}.md").write_bytes(b"rung\r\n")
    (clone / "data" / "vault").mkdir()
    return clone


def _seal_all(clone: Path, source: dict[str, bytes]) -> None:
    for name, files in material.contents(source, clone).items():
        material.seal(clone / "data" / "vault" / name, files, PASSWORDS[material.password_key(name)])


def test_each_zip_opens_only_with_its_own_slide_password(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    _seal_all(clone, _source())
    report = vault_check.Report()

    opened = vault_check.open_all(clone / "data" / "vault", PASSWORDS, report)

    assert report.exit_code == 0 and sorted(opened) == sorted(material.zip_names())
    assert sorted(opened["judge-02.zip"]) == ["step_01_x.py", "step_02_x.py"]
    assert [name for name in opened if name.startswith("rescue-")] == ["rescue-02.zip", "rescue-03.zip"]
    # Rescue 3 is step 2's checkpoint with rungs 1 and 2, sealed with the step 2 slide's password.
    assert sorted(read_vault(clone / "data" / "vault" / "rescue-03.zip", PASSWORDS["STEP_2"])) == [
        "app/main.py", "rung-1.md", "rung-2.md"]
    with pytest.raises(WrongPassword):
        read_vault(clone / "data" / "vault" / "rescue-03.zip", PASSWORDS["STEP_3"])


def test_a_day_180_pack_is_its_own_step_with_the_hidden_suite_and_the_record() -> None:
    zips = material.contents(_source(), Path("unused"))

    # Each Day 180 step starts from the aged app, so it carries no Day 180 step before it.
    assert sorted(zips["judge-05.zip"]) == ["backlog_01_a.py", "backlog_02_b.py", "places.json", "step_01_x.py",
                                            "step_02_x.py", "step_03_x.py", "step_05_x.py"]
    record = json.loads(zips["judge-05.zip"]["places.json"])
    assert record == {"replaced": [], "retired": ["backlog_01_a.py::test_old"],
                      "lanes": {"a": {"places": [], "passing": ["backlog_02_b.py::test_new"]}}}
    assert zips["judge-final.zip"] == zips["judge-07.zip"]


def test_a_day_180_pack_stops_at_the_request_the_round_was_frozen_after() -> None:
    source = _source()
    source["backlog/backlog_03_c.py"] = b'RETIRES = {"backlog_02_b.py::test_new": None}\n'

    pack = material.contents(source, Path("unused"))["judge-04.zip"]

    assert "backlog_02_b.py" in pack and "backlog_03_c.py" not in pack
    assert json.loads(pack["places.json"])["retired"] == ["backlog_01_a.py::test_old"]


def test_the_day_180_round_is_both_aged_sandboxes_byte_for_byte(tmp_path: Path) -> None:
    source = tmp_path / "source"
    for name, data in _source().items():
        (source / name).parent.mkdir(parents=True, exist_ok=True)
        (source / name).write_bytes(data)

    round_zip = material.contents(material.read_tree(source), tmp_path)[material.DAY180_ZIP]

    assert sorted(round_zip) == [f"{lane}/{name}" for lane in ("A", "B")
                                 for name in (".git/HEAD", ".git/objects/ab/cdef", "app/main.py")]
    assert round_zip["A/.git/objects/ab/cdef"] == GIT_OBJECT
    assert material.password_key(material.DAY180_ZIP) == "DAY180"


def test_an_edited_rung_makes_the_vault_stale(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    _seal_all(clone, _source())
    opened = vault_check.open_all(clone / "data" / "vault", PASSWORDS, vault_check.Report())
    current = vault_check.Report()
    vault_check.check_current(opened, clone, current)

    (clone / "data" / "steps" / "02" / "rung" / "rung-2.md").write_text("changed\n", encoding="utf-8")
    stale = vault_check.Report()
    vault_check.check_current(opened, clone, stale)

    assert current.failed == []
    assert [message.split()[0] for message in stale.failed] == ["rescue-03.zip"]


def test_a_missing_or_stray_file_fails(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    _seal_all(clone, _source())
    (clone / "data" / "vault" / "judge-04.zip").unlink()
    (clone / "data" / "vault" / "notes.txt").write_text("x", encoding="utf-8")
    report = vault_check.Report()

    vault_check.check_names(clone / "data" / "vault", report)

    assert report.exit_code == 1 and len(report.failed) == 2


def test_a_checkpoint_below_100_percent_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    clone = _clone(tmp_path)
    source = _source()
    source["judge/step_01_x.py"] = b'def test_x(api):\n    """The starter has no loans"""\n    assert api.post("/api/loans", json={}).status_code == 422\n'
    _seal_all(clone, source)
    shop = Workshop(clone=clone, home=tmp_path / "home", keep=tmp_path / "keep")
    vault_check._write_lane(shop, material.read_tree(CLONE_ROOT / "data" / "starter"))
    report = vault_check.Report()

    vault_check._record("checkpoint 01", vault_check.score(shop, "1", PASSWORDS), report)

    assert report.exit_code == 1 and "does not score 100%" in report.failed[0]


def test_without_passwords_the_check_is_not_confirmed(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    monkeypatch.setenv(material.PASSWORDS_VAR, str(tmp_path / "nowhere.env"))
    caplog.set_level(logging.INFO, logger="workshop")

    assert build_vault.check(CLONE_ROOT) == 3
    assert "vault: not confirmed (no passwords)" in caplog.text


def test_new_passwords_are_sayable_distinct_and_written_once(tmp_path: Path) -> None:
    path = tmp_path / "facilitator" / "passwords.env"

    material.new_passwords(path)
    passwords = material.read_passwords(path)

    steps = [value for key, value in passwords.items() if key != "FACILITATOR"]
    assert all(re.fullmatch(r"[a-z]+-[a-z]+-\d\d", value) for value in steps)
    assert len(set(passwords.values())) == len(material.PASSWORD_KEYS)
    with pytest.raises(WorkshopError, match="not overwritten"):
        material.new_passwords(path)
    path.write_text("STEP_1=only-one-11\n", encoding="utf-8")
    with pytest.raises(WorkshopError, match="no password for STEP_2"):
        material.read_passwords(path)


def test_a_zip_that_does_not_reopen_leaves_the_vault_alone(
        tmp_path: Path, monkeypatch: pytest.MonkeyPatch, caplog: pytest.LogCaptureFixture) -> None:
    clone = _clone(tmp_path)
    for name, data in _source().items():
        path = clone / "facilitator" / "source" / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
    keys = tmp_path / "passwords.env"
    keys.write_text("".join(f"{key}={value}\n" for key, value in PASSWORDS.items()), encoding="utf-8")
    monkeypatch.setenv(material.PASSWORDS_VAR, str(keys))
    real = material.seal

    def damaged(path: Path, files: dict[str, bytes], password: str) -> None:
        real(path, files, password)
        if path.name == "rescue-03.zip":
            path.write_bytes(path.read_bytes()[:40])

    monkeypatch.setattr(material, "seal", damaged)

    assert build_vault.build(clone) == 1
    assert "rescue-03.zip is damaged" in caplog.text and "data/vault/ was not touched" in caplog.text
    assert list((clone / "data" / "vault").iterdir()) == []


def _aged_round(tmp_path: Path, *, dirty: bool = False) -> dict[str, bytes]:
    from src.workshop.lanes import commit_all, git, init_repository

    files: dict[str, bytes] = {}
    for lane in ("A", "B"):
        folder = tmp_path / "aged" / lane
        (folder / "app").mkdir(parents=True)
        (folder / "app" / "main.py").write_text("AGED = True\r\n", encoding="utf-8")
        init_repository(folder)
        commit_all(folder, "request 36")
        git(folder, "tag", "day-180")
        if dirty:
            (folder / "app" / "main.py").write_text("changed after the freeze\n", encoding="utf-8")
        files.update({f"{lane}/{path.relative_to(folder).as_posix()}": path.read_bytes()
                      for path in folder.rglob("*") if path.is_file()})
    return files


def test_the_sealed_round_opens_tagged_and_clean(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    report = vault_check.Report()
    vault_check.check_round(_aged_round(tmp_path), tmp_path / "work", report)
    assert report.exit_code == 0

    dirty = vault_check.Report()
    vault_check.check_round(_aged_round(tmp_path / "second", dirty=True), tmp_path / "work-2", dirty)
    assert [message.split(":")[1].strip()[:6] for message in dirty.failed] == ["lane A", "lane B"]
