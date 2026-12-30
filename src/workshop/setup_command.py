"""`workshop setup`: the one-time install. The clone's environment, and the app's packages kept for later.

Nothing here makes a round: `open` does, from the packages downloaded now, so it needs no network.
"""
from __future__ import annotations

import logging
import sys
from pathlib import Path
from typing import Optional

from src.workshop.shop import Workshop, WorkshopError, run, venv_python
from src.workshop.writes import make_folder

log = logging.getLogger("workshop")

MIN_PYTHON = (3, 11)


def setup(shop: Workshop) -> int:
    if sys.version_info < MIN_PYTHON:
        raise WorkshopError(f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is needed; this is {sys.version.split()[0]}.")
    refuse_inside_clone(shop)
    ensure_venv(shop.clone / ".venv", shop.clone / "requirements.txt")
    download_wheels(shop)
    log.info("✅ installed. On the day, `.\\scripts\\open.bat day1` opens the first round.")
    return 0


def refuse_inside_clone(shop: Workshop) -> None:
    clone = shop.clone.resolve()
    for folder, what in ((shop.home, "the rounds"), (shop.keep, "the typed passwords")):
        if folder.resolve().is_relative_to(clone):
            raise WorkshopError(f"{what} must live outside the clone, or an agent could read the vault.")


def download_wheels(shop: Workshop) -> None:
    """The starter's packages as files, so every sandbox installs from them without the network."""
    make_folder(shop.wheels)
    python = venv_python(shop.clone / ".venv")
    log.info("ℹ️ downloading the app's packages into %s", shop.wheels)
    done = run([str(python), "-m", "pip", "download", "-q", "--disable-pip-version-check", "--dest", str(shop.wheels),
                "-r", str(shop.clone / "data" / "starter" / "requirements.txt")], timeout=900, capture=False)
    if done.returncode != 0:
        raise WorkshopError("the app's packages could not be downloaded; the lines above say why. "
                            "A network proxy is the usual cause.")


def ensure_venv(venv: Path, requirements: Path, *, wheels: Optional[Path] = None) -> None:
    """An environment with these requirements; from `wheels` only, without the network, when given."""
    python = venv_python(venv)
    if not python.is_file():
        log.info("ℹ️ creating %s", venv)
        done = run([sys.executable, "-m", "venv", str(venv)], timeout=300, capture=False)
        if done.returncode != 0:
            raise WorkshopError(f"could not create {venv}.")
    log.info("ℹ️ installing %s into %s", requirements.name, venv)
    source = ["--no-index", "--find-links", str(wheels)] if wheels else []
    done = run([str(python), "-m", "pip", "install", "-q", "--disable-pip-version-check", *source,
                "-r", str(requirements)], timeout=900, capture=False)
    if done.returncode == 0:
        return
    if wheels:
        raise WorkshopError(f"{venv.parent.name} could not install its packages from the ones .\\setup.bat downloaded. "
                            "Run .\\setup.bat again while you have the network, then this command again.")
    raise WorkshopError("pip install failed; the lines above say why. A network proxy is the usual cause.")
