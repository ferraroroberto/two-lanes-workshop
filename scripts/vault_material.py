"""What each vault zip holds, which password seals it, and where the passwords live.

Everything is built from one tree, `facilitator/source/` (or its copy inside `solutions.zip`)
plus the rung templates in `steps/`, so a check can tell a stale zip from a current one.
"""
from __future__ import annotations

import os
import secrets
from pathlib import Path
from typing import Optional

import pyzipper

from src.workshop.judge.packs import LAST_STEP
from src.workshop.rescue import FIRST as FIRST_RESCUE
from src.workshop.shop import WorkshopError, run

#: Names a passwords file anywhere on the facilitator's machine.
PASSWORDS_VAR = "TWO_LANES_PASSWORDS"
FINAL_ZIP, SOLUTIONS_ZIP = "judge-final.zip", "solutions.zip"
STEPS = range(1, LAST_STEP + 1)
RESCUES = range(FIRST_RESCUE, LAST_STEP + 1)
PASSWORD_KEYS = (*(f"STEP_{step}" for step in STEPS), "FINAL", "FACILITATOR")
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
    return [*judges, FINAL_ZIP, *(f"rescue-{step:02d}.zip" for step in RESCUES), SOLUTIONS_ZIP]


def password_key(zip_name: str) -> str:
    """Which password seals a zip: a rescue opens with the slide of the step before it."""
    if zip_name == FINAL_ZIP:
        return "FINAL"
    if zip_name == SOLUTIONS_ZIP:
        return "FACILITATOR"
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
            files[name] = line_endings(name, path.read_bytes())
    return files


def subtree(files: dict[str, bytes], folder: str) -> dict[str, bytes]:
    prefix = f"{folder}/"
    return {name.removeprefix(prefix): data for name, data in files.items() if name.startswith(prefix)}


def solution(source: dict[str, bytes], step: int) -> dict[str, bytes]:
    files = subtree(source, f"solution-{step:02d}")
    if not files:
        raise WorkshopError(f"the source has no solution-{step:02d}.")
    return files


def _pack(source: dict[str, bytes], step: int) -> dict[str, bytes]:
    """The contract tests for steps 1 to `step`, by file name."""
    tests = subtree(source, "judge")
    pack: dict[str, bytes] = {}
    for number in range(1, step + 1):
        mine = {name: data for name, data in tests.items() if name.startswith(f"step_{number:02d}_")}
        if not mine:
            raise WorkshopError(f"the source has no judge tests for step {number}.")
        pack.update(mine)
    return pack


def _rescue(source: dict[str, bytes], clone: Path, step: int) -> dict[str, bytes]:
    """Lane B at the start of step N: solution N-1 plus the templates of rungs 1 to N-1."""
    files = dict(solution(source, step - 1))
    for number in range(1, step):
        files.update(read_tree(clone / "steps" / f"{number:02d}" / "rung"))
    return files


def contents(source: dict[str, bytes], clone: Path) -> dict[str, dict[str, bytes]]:
    """Every zip's files, from the source tree and the clone's rung templates."""
    zips = {f"judge-{step:02d}.zip": _pack(source, step) for step in STEPS}
    zips[FINAL_ZIP] = _pack(source, LAST_STEP)
    zips.update({f"rescue-{step:02d}.zip": _rescue(source, clone, step) for step in RESCUES})
    zips[SOLUTIONS_ZIP] = source
    return zips


def seal(path: Path, files: dict[str, bytes], password: str) -> None:
    """One AES-256 zip."""
    with pyzipper.AESZipFile(path, "w", compression=pyzipper.ZIP_DEFLATED, encryption=pyzipper.WZ_AES) as archive:
        archive.setpassword(password.encode("utf-8"))
        archive.setencryption(pyzipper.WZ_AES, nbits=256)
        for name in sorted(files):
            archive.writestr(name, files[name])
