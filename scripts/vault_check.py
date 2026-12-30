"""Prove a vault works: every zip opens and is current, every checkpoint and every rescue scores 100%.

Run on the zips just built and, by the gate, on the committed ones. Nothing here prints a password.
"""
from __future__ import annotations

import logging
import os
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

import pyzipper

from scripts import vault_material as material
from src.workshop.judge.command import judge_lane, take_record
from src.workshop.judge.model import PASSED, LaneScore
from src.workshop.judge.packs import FINAL, LAST_STEP, load_pack, step_number
from src.workshop.judge.summary import lane_summary, page_part
from src.workshop.lanes import commit_all, init_repository
from src.workshop.rescue import rescue
from src.workshop.rounds import AGED_TAG, unpack_lane
from src.workshop.shop import DAY180_FIRST_STEP, NO_WINDOW, Workshop, WorkshopError, run
from src.workshop.vault import read_vault
from src.workshop.writes import put_bytes

log = logging.getLogger("workshop")

#: Lane B has a gate from rung 3, with the ratchet in it from rung 5.
FIRST_GATE_STEP = 3
GATE_TIMEOUT_S = 600
#: What a rescue adds to the lane that is not part of the checkpoint.
_NOT_COMPARED = (".git/", ".vscode/")


@dataclass
class Report:
    """What failed and what could not be established; either one keeps the vault from passing."""

    failed: list[str] = field(default_factory=list)
    not_confirmed: list[str] = field(default_factory=list)

    @property
    def exit_code(self) -> int:
        if self.failed:
            return 1
        return 3 if self.not_confirmed else 0

    def fail(self, message: str) -> None:
        log.error("❌ vault: %s", message)
        self.failed.append(message)

    def unknown(self, message: str) -> None:
        log.warning("⚠️ vault: not confirmed: %s", message)
        self.not_confirmed.append(message)


def check_names(vault: Path, report: Report) -> None:
    """The vault holds the zips, its README and nothing else."""
    present = {path.name for path in vault.iterdir()} if vault.is_dir() else set()
    expected = set(material.zip_names())
    if missing := sorted(expected - present):
        report.fail(f"missing from the vault: {', '.join(missing)}")
    if extra := sorted(present - expected - {"README.md"}):
        report.fail(f"does not belong in the vault: {', '.join(extra)}")


def open_all(vault: Path, passwords: dict[str, str], report: Report) -> dict[str, dict[str, bytes]]:
    """Each zip's files, for those that open with their password and are sealed with AES-256."""
    opened = {}
    for name in material.zip_names():
        path = vault / name
        if not path.is_file():
            continue
        try:
            files = read_vault(path, passwords[material.password_key(name)])
        except WorkshopError as exc:
            report.fail(str(exc))
            continue
        with pyzipper.AESZipFile(path) as archive:
            weak = [info.filename for info in archive.infolist() if getattr(info, "wz_aes_strength", None) != 3]
        if weak:
            report.fail(f"{name} holds {len(weak)} file(s) not sealed with AES-256")
            continue
        log.info("✅ %s opens ✓", name)
        opened[name] = files
    return opened


def check_current(opened: dict[str, dict[str, bytes]], clone: Path, report: Report) -> None:
    """Each zip is what the source and the rung templates give today."""
    sealed = opened.get(material.SOLUTIONS_ZIP)
    if sealed is None:
        return
    local = clone / "facilitator" / "source"
    if local.is_dir() and material.read_tree(local) != sealed:
        report.fail("facilitator/source differs from solutions.zip. If you edited it, rebuild the vault; if the "
                    "zip is newer, extract it over a clean folder instead (docs/facilitator-guide.md)")
    try:
        expected = material.contents(sealed, clone)
    except WorkshopError as exc:
        report.fail(str(exc))
        return
    for name, files in expected.items():
        if name in opened and _normal(opened[name]) != _normal(files):
            report.fail(f"{name} is out of date: rebuild the vault")


def _normal(files: dict[str, bytes]) -> dict[str, bytes]:
    return {name: material.line_endings(name, data) for name, data in files.items()}


def _write_lane(shop: Workshop, files: dict[str, bytes]) -> Path:
    """A lane B holding these files, with the git history the judge and the rescue expect."""
    lane = shop.lane("b")
    for name, data in files.items():
        put_bytes(lane / name, data)
    init_repository(lane)
    commit_all(lane, "checkpoint")
    return lane


def score(shop: Workshop, label: str, passwords: dict[str, str]) -> LaneScore:
    """The real judge on this workshop's lane B, with the pack from the shop's vault."""
    key = "FINAL" if label == FINAL else f"STEP_{label}"
    pack = load_pack(shop, label, ask=lambda prompt: passwords[key])
    record, day180 = take_record(pack, label)
    return judge_lane(shop, "b", pack, step_number(label), record=record, day180=day180)


def _record(what: str, found: LaneScore, report: Report) -> None:
    if found.clean:
        log.info("✅ %s: %d/%d · %s · %d status ✓", what, found.count(PASSED), len(found.tests), page_part(found),
                 found.most_spellings)
        return
    report.fail(f"{what} does not score 100%. {lane_summary(found)}")
    for test in found.tests:
        if test.outcome != PASSED:
            log.error("     %s %s: %s", test.outcome, test.name, test.detail)


def run_gate(lane: Path, what: str, report: Report) -> None:
    """The checkpoint's own `gate.bat`, whose last line is the verdict."""
    if sys.platform != "win32":
        report.unknown(f"{what}: gate.bat runs on Windows only")
        return
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ.get('PATH', '')}"}
    try:
        done = subprocess.run(
            ["cmd", "/c", ".\\gate.bat"], cwd=lane, env=env, capture_output=True, text=True, errors="replace",
            stdin=subprocess.DEVNULL, creationflags=NO_WINDOW, timeout=GATE_TIMEOUT_S, check=False,
        )
    except (OSError, subprocess.TimeoutExpired) as exc:
        report.unknown(f"{what}: gate.bat could not be run ({exc})")
        return
    last = (done.stdout.strip().splitlines() or [""])[-1].strip()
    if done.returncode == 0 and last == "GATE PASS":
        log.info("✅ %s: gate.bat ends GATE PASS", what)
        return
    report.fail(f"{what}: gate.bat exit {done.returncode}, last line {last!r}")
    log.error("%s", "\n".join((done.stdout + done.stderr).strip().splitlines()[-15:]))


def score_checkpoints(root: Path, source: dict[str, bytes], passwords: dict[str, str], work: Path,
                      report: Report) -> None:
    """Each solution against its step's pack, then its own gate; the last one against the final pack too."""
    for step in material.STEPS:
        what = f"checkpoint {step:02d}"
        home = work / f"checkpoint-{step}"
        shop = Workshop(clone=root, home=home, keep=home.with_name(f"{home.name}-keep")).for_step(str(step))
        lane = _write_lane(shop, material.solution(source, step))
        _record(f"{what} on judge {step}", score(shop, str(step), passwords), report)
        if step == LAST_STEP:
            _record(f"{what} on judge final", score(shop, FINAL, passwords), report)
        # A Day 180 checkpoint is the facilitator's reference app with the step made, which has no gate of its own.
        if FIRST_GATE_STEP <= step < DAY180_FIRST_STEP:
            run_gate(lane, what, report)


def _lane_files(lane: Path) -> dict[str, bytes]:
    return {name: data for name, data in material.read_tree(lane).items() if not name.startswith(_NOT_COMPARED)}


def score_rescues(root: Path, source: dict[str, bytes], passwords: dict[str, str], work: Path,
                  report: Report) -> None:
    """The real rescue on a broken lane B restores a lane the previous step's judge scores 100%."""
    for step in material.RESCUES:
        home = work / f"rescue-{step}"
        shop = Workshop(clone=root, home=home, keep=home.with_name(f"{home.name}-keep")).for_step(str(step))
        lane = _write_lane(shop, {"app/main.py": b"this lane is broken(\n", "notes.txt": b"left over\n"})
        try:
            rescue(shop, step, ask=lambda prompt: passwords[f"STEP_{step - 1}"])
        except WorkshopError as exc:
            report.fail(f"rescue {step} failed: {exc}")
            continue
        what = f"rescue {step:02d} on judge {step - 1}"
        # The very tree already scored as the checkpoint needs no second run.
        if _lane_files(lane) == _normal(material.solution(source, step - 1)):
            log.info("✅ %s: restores checkpoint %02d exactly, scored above", what, step - 1)
        else:
            _record(what, score(shop, str(step - 1), passwords), report)


def check_round(files: dict[str, bytes], work: Path, report: Report) -> None:
    """The sealed round opens as `scripts\\open.bat day180` opens it: each lane whole, tagged, with nothing uncommitted."""
    for lane in ("A", "B"):
        target = work / "day180" / lane
        try:
            unpack_lane(files, lane, target)
        except WorkshopError as exc:
            report.fail(f"{material.DAY180_ZIP}: {exc}")
            continue
        tagged = run(["git", "-C", str(target), "rev-parse", "-q", "--verify", f"refs/tags/{AGED_TAG}"], timeout=60)
        status = run(["git", "-C", str(target), "status", "--porcelain"], timeout=60)
        if tagged.returncode != 0:
            report.fail(f"{material.DAY180_ZIP}: lane {lane} has no commit tagged {AGED_TAG}")
        elif status.returncode != 0 or status.stdout.strip():
            report.fail(f"{material.DAY180_ZIP}: lane {lane} opens with uncommitted changes, so every file would "
                        f"count as touched")
        else:
            log.info("✅ %s: lane %s opens at %s, clean", material.DAY180_ZIP, lane, AGED_TAG)


def check_no_password_committed(clone: Path, passwords: dict[str, str], report: Report) -> None:
    """No password in a tracked file, nor anywhere in this branch's history."""
    listed = run(["git", "-C", str(clone), "ls-files", "-z"], timeout=60)
    history = run(["git", "-C", str(clone), "log", "-p", "--no-color", "--no-textconv", "HEAD"], timeout=120)
    if listed.returncode != 0 or history.returncode != 0:
        report.unknown("git could not be read, so nothing says no password is committed")
        return
    secrets_ = [value.encode("utf-8") for value in passwords.values()]
    for name in filter(None, listed.stdout.split("\0")):
        path = clone / name
        if path.is_file() and any(secret in path.read_bytes() for secret in secrets_):
            report.fail(f"a password is written in the tracked file {name}")
    if any(value in history.stdout for value in passwords.values()):
        report.fail("a password is written somewhere in this branch's history")


def check_vault(root: Path, clone: Path, passwords: dict[str, str]) -> Report:
    """Check the zips in `root/data/vault` against the source they hold and the clone's rung templates."""
    report = Report()
    check_names(root / "data" / "vault", report)
    opened = open_all(root / "data" / "vault", passwords, report)
    check_current(opened, clone, report)
    # Scoring a vault that is already wrong would only bury the first cause.
    if report.failed or len(opened) != len(material.zip_names()):
        return report
    source = opened[material.SOLUTIONS_ZIP]
    with tempfile.TemporaryDirectory(prefix="vault-", ignore_cleanup_errors=True) as temp:
        work = Path(temp)
        check_round(opened[material.DAY180_ZIP], work, report)
        score_checkpoints(root, source, passwords, work, report)
        score_rescues(root, source, passwords, work, report)
    return report
