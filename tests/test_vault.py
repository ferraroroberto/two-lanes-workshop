"""The vault build and its check, on a made-up source and made-up passwords.

The real zips are proven by the gate's vault stage; these hold the checks themselves to account.
"""
from __future__ import annotations

import logging
import re
from pathlib import Path

import pytest

from scripts import build_vault, vault_check
from scripts import vault_material as material
from src.workshop.shop import CLONE_ROOT, Workshop, WorkshopError
from src.workshop.vault import WrongPassword, read_vault

PASSWORDS = {key: f"fixture-{key.lower()}-00" for key in material.PASSWORD_KEYS}


def _source() -> dict[str, bytes]:
    """The shape of facilitator/source: one tiny solution and one tiny test per step."""
    files = {f"judge/step_{step:02d}_x.py": b"def test_x(api):\n    pass\n" for step in material.STEPS}
    files.update({f"solution-{step:02d}/app/main.py": f"STEP = {step}\n".encode() for step in material.STEPS})
    return files


def _clone(tmp_path: Path) -> Path:
    clone = tmp_path / "clone"
    for step in material.STEPS:
        rung = clone / "steps" / f"{step:02d}" / "rung"
        rung.mkdir(parents=True)
        (rung / f"rung-{step}.md").write_bytes(b"rung\r\n")
    (clone / "vault").mkdir()
    return clone


def _seal_all(clone: Path, source: dict[str, bytes]) -> None:
    for name, files in material.contents(source, clone).items():
        material.seal(clone / "vault" / name, files, PASSWORDS[material.password_key(name)])


def test_each_zip_opens_only_with_its_own_slide_password(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    _seal_all(clone, _source())
    report = vault_check.Report()

    opened = vault_check.open_all(clone / "vault", PASSWORDS, report)

    assert report.exit_code == 0 and sorted(opened) == sorted(material.zip_names())
    assert sorted(opened["judge-02.zip"]) == ["step_01_x.py", "step_02_x.py"]
    # Rescue 3 is step 2's checkpoint with rungs 1 and 2, sealed with the step 2 slide's password.
    assert sorted(read_vault(clone / "vault" / "rescue-03.zip", PASSWORDS["STEP_2"])) == [
        "app/main.py", "rung-1.md", "rung-2.md"]
    with pytest.raises(WrongPassword):
        read_vault(clone / "vault" / "rescue-03.zip", PASSWORDS["STEP_3"])


def test_an_edited_rung_makes_the_vault_stale(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    _seal_all(clone, _source())
    opened = vault_check.open_all(clone / "vault", PASSWORDS, vault_check.Report())
    current = vault_check.Report()
    vault_check.check_current(opened, clone, current)

    (clone / "steps" / "02" / "rung" / "rung-2.md").write_text("changed\n", encoding="utf-8")
    stale = vault_check.Report()
    vault_check.check_current(opened, clone, stale)

    assert current.failed == []
    assert [message.split()[0] for message in stale.failed] == [f"rescue-{n:02d}.zip" for n in range(3, 8)]


def test_a_missing_or_stray_file_fails(tmp_path: Path) -> None:
    clone = _clone(tmp_path)
    _seal_all(clone, _source())
    (clone / "vault" / "judge-04.zip").unlink()
    (clone / "vault" / "notes.txt").write_text("x", encoding="utf-8")
    report = vault_check.Report()

    vault_check.check_names(clone / "vault", report)

    assert report.exit_code == 1 and len(report.failed) == 2


def test_a_checkpoint_below_100_percent_fails(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("GIT_CONFIG_GLOBAL", str(tmp_path / "gitconfig"))
    clone = _clone(tmp_path)
    source = _source()
    source["judge/step_01_x.py"] = b'def test_x(api):\n    """The starter has no loans"""\n    assert api.post("/api/loans", json={}).status_code == 422\n'
    _seal_all(clone, source)
    shop = Workshop(clone=clone, home=tmp_path / "home", keep=tmp_path / "keep")
    vault_check._write_lane(shop, material.read_tree(CLONE_ROOT / "starter"))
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
        if path.name == "rescue-04.zip":
            path.write_bytes(path.read_bytes()[:40])

    monkeypatch.setattr(material, "seal", damaged)

    assert build_vault.build(clone) == 1
    assert "rescue-04.zip is damaged" in caplog.text and "vault/ was not touched" in caplog.text
    assert list((clone / "vault").iterdir()) == []
