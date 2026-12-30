"""What each vault zip holds, which password seals it, and where the passwords live.

Everything is built from one tree, `facilitator/source/` (or its copy inside `solutions.zip`)
plus the rung templates in `data/steps/`, so a check can tell a stale zip from a current one.
A Day 180 judge pack is the step's own tests, the aging factory's hidden suite and the step's
places record; the Day 180 round is the shipped run's two aged sandboxes, git history included.
"""
from __future__ import annotations

import json
import os
import secrets
from pathlib import Path
from typing import Optional

import pyzipper

from src.workshop.judge.packs import LAST_STEP, PLACES_FILE, retired_by, retires_in
from src.workshop.rescue import FIRST as FIRST_RESCUE
from src.workshop.rescue import LAST as LAST_RESCUE
from src.workshop.shop import DAY180_FIRST_STEP, WorkshopError, run

#: Names a passwords file anywhere on the facilitator's machine.
PASSWORDS_VAR = "TWO_LANES_PASSWORDS"
FINAL_ZIP, SOLUTIONS_ZIP, DAY180_ZIP = "judge-final.zip", "solutions.zip", "day180.zip"
STEPS = range(1, LAST_STEP + 1)
RESCUES = range(FIRST_RESCUE, LAST_RESCUE + 1)
PASSWORD_KEYS = (*(f"STEP_{step}" for step in STEPS), "FINAL", "DAY180", "FACILITATOR")
#: The source folder of the Day 180 round: the aged sandboxes `A/` and `B/`, and each step's places record.
DAY180 = "day180"
#: Day 1's judge packs, which stay in the Day 180 packs as part of the hidden suite.
DAY1_PREFIXES = tuple(f"step_{step:02d}_" for step in range(1, DAY180_FIRST_STEP))
_LEFT_OUT = ("__pycache__", ".pytest_cache", ".ruff_cache", ".venv")
#: Short Spanish words with no accents or ñ, so any keyboard in the room types them.
_WORDS = (
    "sol luna mar rio pan sal uva pera kiwi coco miel flor hoja rama roca nube lago isla "
    "faro puente tren barco bote vela mapa globo dado pato gato lobo oso pez rana foca "
    "mono cebra tigre koala burro vaca cabra oveja gallo pollo mesa silla taza vaso plato "
    "queso arroz sopa tarta fresa mango melon limon higo nuez trigo maiz lana seda tela "
    "bota gorro capa guante reloj llave puerta techo muro torre plaza calle parque bosque "
    "campo playa ola duna volcan cueva piano flauta tambor arpa disco libro papel tinta "
    "lapiz goma regla rueda motor tuerca pala cubo cesta bolsa caja bici moto cometa"
).split()


def passwords_file(clone: Path) -> Optional[Path]:
    """The passwords file in force: the one the variable names, else this checkout's or the primary's."""
    named = os.environ.get(PASSWORDS_VAR)
    if named:
        candidates = [Path(named)]
    else:
        candidates = [folder / "facilitator" / "passwords.env" for folder in (clone, _primary_checkout(clone)) if folder]
    return next((path for path in candidates if path.is_file()), None)


def _primary_checkout(clone: Path) -> Optional[Path]:
    """The checkout a git worktree belongs to, where the facilitator keeps the passwords."""
    try:
        done = run(["git", "-C", str(clone), "rev-parse", "--path-format=absolute", "--git-common-dir"], timeout=30)
    except WorkshopError:
        return None
    return Path(done.stdout.strip()).parent if done.returncode == 0 and done.stdout.strip() else None


def read_passwords(path: Path) -> dict[str, str]:
    """Every password by its key. Raises when one is missing or two are the same; never shows one."""
    found: dict[str, str] = {}
    for line in path.read_text(encoding="utf-8-sig").splitlines():
        key, equals, value = line.strip().partition("=")
        if equals and not key.startswith("#"):
            found[key.strip()] = value.strip()
    missing = [key for key in PASSWORD_KEYS if not found.get(key)]
    if missing:
        raise WorkshopError(f"{path.name} has no password for {', '.join(missing)}.")
    if len({found[key] for key in PASSWORD_KEYS}) != len(PASSWORD_KEYS):
        raise WorkshopError(f"{path.name} uses the same password twice; each zip's password must be its own.")
    return {key: found[key] for key in PASSWORD_KEYS}


def _password(words: int) -> str:
    chosen = "-".join(secrets.choice(_WORDS) for _ in range(words))
    return f"{chosen}-{10 + secrets.randbelow(90)}"


def new_passwords(path: Path) -> None:
    """Write a fresh set once. An existing file is never touched: it opens the committed zips."""
    if path.exists():
        raise WorkshopError(f"{path} already exists and is not overwritten. Delete it yourself to start again.")
    chosen: dict[str, str] = {}
    for key in PASSWORD_KEYS:
        # The facilitator's opens every solution and is typed alone, so it is longer.
        password = _password(4 if key == "FACILITATOR" else 2)
        while password in chosen.values():
            password = _password(2)
        chosen[key] = password
    # runtime-write-exempt: the git-ignored facilitator folder, made for that file
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = ["# Vault passwords. Never commit this file; keep a copy somewhere safe."]
    # runtime-write-exempt: the facilitator's git-ignored passwords file, asked for by name
    path.write_text("\n".join(lines + [f"{key}={value}" for key, value in chosen.items()]) + "\n", encoding="utf-8")


def zip_names() -> list[str]:
    judges = [f"judge-{step:02d}.zip" for step in STEPS]
    return [*judges, FINAL_ZIP, *(f"rescue-{step:02d}.zip" for step in RESCUES), DAY180_ZIP, SOLUTIONS_ZIP]


def password_key(zip_name: str) -> str:
    """Which password seals a zip: a rescue opens with the slide of the step before it."""
    if zip_name == FINAL_ZIP:
        return "FINAL"
    if zip_name == SOLUTIONS_ZIP:
        return "FACILITATOR"
    if zip_name == DAY180_ZIP:
        return "DAY180"
    kind, number = zip_name.removesuffix(".zip").split("-")
    return f"STEP_{int(number) - (kind == 'rescue')}"


def line_endings(name: str, data: bytes) -> bytes:
    """CRLF for batch files, whose labels need it, and LF for the rest, whatever the checkout did."""
    unix = data.replace(b"\r\n", b"\n")
    return unix.replace(b"\n", b"\r\n") if name.endswith(".bat") else unix


def read_tree(folder: Path) -> dict[str, bytes]:
    """Every file under a folder by its relative path, caches left out."""
    files = {}
    for path in sorted(folder.rglob("*")):
        parts = path.relative_to(folder).parts
        if path.is_file() and not set(parts) & set(_LEFT_OUT) and path.suffix != ".pyc":
            name = "/".join(parts)
            files[name] = exact(name, path.read_bytes())
    return files


def exact(name: str, data: bytes) -> bytes:
    """A file as sealed: an aged sandbox byte for byte, so its git objects and its commits still match."""
    return data if name.startswith(f"{DAY180}/") else line_endings(name, data)


def subtree(files: dict[str, bytes], folder: str) -> dict[str, bytes]:
    prefix = f"{folder}/"
    return {name.removeprefix(prefix): data for name, data in files.items() if name.startswith(prefix)}


def solution(source: dict[str, bytes], step: int) -> dict[str, bytes]:
    files = subtree(source, f"solution-{step:02d}")
    if not files:
        raise WorkshopError(f"the source has no solution-{step:02d}.")
    return files


def _pack(source: dict[str, bytes], step: int) -> dict[str, bytes]:
    """The contract tests for steps 1 to `step`, by file name; a Day 180 step's are its own."""
    if step >= DAY180_FIRST_STEP:
        return _day180_pack(source, step)
    tests = subtree(source, "judge")
    pack: dict[str, bytes] = {}
    for number in range(1, step + 1):
        mine = {name: data for name, data in tests.items() if name.startswith(f"step_{number:02d}_")}
        if not mine:
            raise WorkshopError(f"the source has no judge tests for step {number}.")
        pack.update(mine)
    return pack


def _day180_pack(source: dict[str, bytes], step: int) -> dict[str, bytes]:
    """The step's own tests, the hidden suite in force at the freeze, and the step's places record.

    The suite stops at the request the round was frozen after: the backlog goes on past it.
    The record gains, per lane, `passing` from the freeze, and `retired`: the hidden-suite tests a
    later request took out of force, read from the RETIRES tables, so the judge counts only the
    tests the aged apps were held to.
    """
    tests = subtree(source, "judge")
    pack = {name: data for name, data in tests.items() if name.startswith((*DAY1_PREFIXES, f"step_{step:02d}_"))}
    if not any(name.startswith(f"step_{step:02d}_") for name in pack):
        raise WorkshopError(f"the source has no judge tests for step {step}.")
    frozen = source.get(f"{DAY180}/freeze.json")
    if frozen is None:
        raise WorkshopError(f"the source has no {DAY180}/freeze.json: freeze the shipped run first.")
    freeze = json.loads(frozen.decode("utf-8"))
    suite = {name: data for name, data in subtree(source, "backlog").items()
             if "/" not in name and name.startswith("backlog_") and name.endswith(".py")
             and _request_of(name) <= freeze["request"]}
    if not suite:
        raise WorkshopError("the source has no hidden suite in backlog/.")
    pack.update(suite)
    places = source.get(f"{DAY180}/places-{step:02d}.json")
    if places is None:
        raise WorkshopError(f"the source has no {DAY180}/places-{step:02d}.json.")
    passing = freeze["passing"]
    record = json.loads(places.decode("utf-8"))
    for name, lane in record["lanes"].items():
        lane["passing"] = passing[name]
    tables = {_request_of(name): retires_in(data.decode("utf-8")) for name, data in suite.items()}
    record["retired"] = sorted(retired_by(tables, max(tables)))
    pack[PLACES_FILE] = (json.dumps(record, indent=1, ensure_ascii=False) + "\n").encode("utf-8")
    return pack


def _request_of(suite_file: str) -> int:
    """The backlog request a hidden-suite file, `backlog_NN_<topic>.py`, belongs to."""
    return int(suite_file.removeprefix("backlog_")[:2])


def _round(source: dict[str, bytes]) -> dict[str, bytes]:
    """The Day 180 round: the two aged sandboxes under `A/` and `B/`, as `scripts\\open.bat day180` unpacks them."""
    files = {f"{lane}/{name}": data for lane in ("A", "B") for name, data in subtree(source, f"{DAY180}/{lane}").items()}
    if not all(f"{lane}/.git/HEAD" in files for lane in ("A", "B")):
        raise WorkshopError(f"the source has no aged sandboxes with their git history in {DAY180}/A and {DAY180}/B.")
    return files


def _rescue(source: dict[str, bytes], clone: Path, step: int) -> dict[str, bytes]:
    """Lane B at the start of step N: solution N-1 plus the templates of rungs 1 to N-1."""
    files = dict(solution(source, step - 1))
    for number in range(1, step):
        files.update(read_tree(clone / "data" / "steps" / f"{number:02d}" / "rung"))
    return files


def contents(source: dict[str, bytes], clone: Path) -> dict[str, dict[str, bytes]]:
    """Every zip's files, from the source tree and the clone's rung templates."""
    zips = {f"judge-{step:02d}.zip": _pack(source, step) for step in STEPS}
    zips[FINAL_ZIP] = _pack(source, LAST_STEP)
    zips.update({f"rescue-{step:02d}.zip": _rescue(source, clone, step) for step in RESCUES})
    zips[DAY180_ZIP] = _round(source)
    zips[SOLUTIONS_ZIP] = source
    return zips


def seal(path: Path, files: dict[str, bytes], password: str) -> None:
    """One AES-256 zip."""
    with pyzipper.AESZipFile(path, "w", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(password.encode("utf-8"))
        archive.setencryption(pyzipper.WZ_AES, nbits=256)
        for name in sorted(files):
            archive.writestr(name, files[name])
