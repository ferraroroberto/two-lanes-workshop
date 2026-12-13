"""The vault reader, shared by rescue and the judge, and the passwords people have typed.

A password is stored only after it has opened its zip, and is never printed.
"""
from __future__ import annotations

import getpass
import json
import logging
import zipfile
import zlib
from collections.abc import Callable, Sequence
from pathlib import Path, PurePosixPath

import pyzipper

from src.workshop.shop import WorkshopError
from src.workshop.writes import put_text

log = logging.getLogger("workshop")

Ask = Callable[[str], str]


class WrongPassword(WorkshopError):
    """The zip is sound and the password does not open it."""


def read_vault(zip_path: Path, password: str) -> dict[str, bytes]:
    """Every file in the zip, by its path inside it."""
    try:
        with pyzipper.AESZipFile(zip_path) as archive:
            archive.setpassword(password.encode("utf-8"))
            return {info.filename: archive.read(info) for info in archive.infolist() if not info.is_dir()}
    except RuntimeError as exc:
        if "password" not in str(exc).lower():
            raise WorkshopError(f"{zip_path.name} could not be read: {exc}") from exc
        raise WrongPassword(f"that password does not open {zip_path.name}.") from exc
    except (zipfile.BadZipFile, pyzipper.BadZipFile, zlib.error, OSError) as exc:
        raise WorkshopError(f"{zip_path.name} is damaged or unreadable ({exc}). Try `git pull`.") from exc


def entry_parts(name: str) -> tuple[str, ...]:
    """A zip entry's path parts; one that is absolute, climbs out or names a drive is refused."""
    parts = PurePosixPath(name).parts
    if not parts or name.startswith("/") or "\\" in name or any(part == ".." or ":" in part for part in parts):
        raise WorkshopError(f"the zip holds a path that is not allowed: {name!r}. Nothing was changed.")
    return parts


def load_keys(keys_file: Path) -> dict[str, str]:
    try:
        stored = json.loads(keys_file.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return {}
    except (OSError, ValueError):
        log.warning("⚠️ %s could not be read; passwords will be asked again.", keys_file)
        return {}
    return stored if isinstance(stored, dict) else {}


def store_key(keys_file: Path, zip_name: str, password: str) -> None:
    keys = load_keys(keys_file)
    keys[zip_name] = password
    put_text(keys_file, json.dumps(keys, indent=2) + "\n")


def ask_password(prompt: str) -> str:
    try:
        return getpass.getpass(prompt).strip()
    except (EOFError, KeyboardInterrupt) as exc:
        raise WorkshopError("no password was entered.") from exc


def unlock(zip_path: Path, keys_file: Path, *, prompt: str, ask: Ask = ask_password,
           same_password_as: Sequence[str] = ()) -> dict[str, bytes]:
    """Open a vault zip with a stored password, or ask for it once and remember it.

    `same_password_as` names other vault zips sealed with the same slide's password.
    """
    if not zip_path.is_file():
        raise WorkshopError(f"{zip_path.name} is not in this clone's vault. Try `git pull`.")
    keys = load_keys(keys_file)
    for name in (zip_path.name, *same_password_as):
        if name not in keys:
            continue
        try:
            files = read_vault(zip_path, keys[name])
        except WrongPassword:
            # security-exempt: logs the two zip names; the stored password is not an argument
            log.warning("⚠️ the password stored for %s does not open %s.", name, zip_path.name)
            continue
        store_key(keys_file, zip_path.name, keys[name])
        return files
    password = ask(prompt)
    files = read_vault(zip_path, password)
    store_key(keys_file, zip_path.name, password)
    return files
