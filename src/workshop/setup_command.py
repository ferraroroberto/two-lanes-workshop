"""`workshop setup`: the two environments, the two workshop lanes and their windows."""
from __future__ import annotations

import logging
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
from typing import Optional

from src.workshop.lanes import commit_all, init_repository, write_settings
from src.workshop.shop import LANES, Workshop, WorkshopError, run, venv_python
from src.workshop.writes import copy_folder, make_folder

log = logging.getLogger("workshop")

MIN_PYTHON = (3, 11)


def setup(shop: Workshop, *, force: bool, open_windows: bool) -> int:
    if sys.version_info < MIN_PYTHON:
        raise WorkshopError(f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or newer is needed; this is {sys.version.split()[0]}.")
    if shop.home.resolve().is_relative_to(shop.clone.resolve()):
        raise WorkshopError("the workshop lanes must live outside the clone, or their agents could read the vault.")
    existing = [shop.lane(name) for name in LANES if shop.lane(name).exists()]
    if existing and not force:
        names = " and ".join(str(lane) for lane in existing)
        raise WorkshopError(
            f"already there: {names}. Nothing was changed. To start again run `setup.bat --force`: "
            "it renames the old folders and keeps them."
        )

    ensure_venv(shop.clone / ".venv", shop.clone / "requirements.txt")
    ensure_venv(shop.venv, shop.clone / "starter" / "requirements.txt")
    if existing:
        set_aside(existing)
    for name in LANES:
        make_lane(shop, name)
        log.info("✅ lane %s: %s", name.upper(), shop.lane(name))
    if open_windows:
        open_lanes(shop)
        log.info("ℹ️ In each window, answer 'Yes, I trust the authors', or the agent stays off.")
    return 0


def ensure_venv(venv: Path, requirements: Path) -> None:
    python = venv_python(venv)
    if not python.is_file():
        log.info("ℹ️ creating %s", venv)
        done = run([sys.executable, "-m", "venv", str(venv)], timeout=300, capture=False)
        if done.returncode != 0:
            raise WorkshopError(f"could not create {venv}.")
    log.info("ℹ️ installing %s into %s", requirements.name, venv)
    done = run([str(python), "-m", "pip", "install", "-q", "--disable-pip-version-check", "-r", str(requirements)],
               timeout=900, capture=False)
    if done.returncode != 0:
        raise WorkshopError("pip install failed; the lines above say why. A network proxy is the usual cause.")


def set_aside(lanes: list[Path]) -> None:
    """Rename old lanes out of the way, all of them or none."""
    stamp = time.strftime("%Y%m%d-%H%M%S")
    moved: list[tuple[Path, Path]] = []
    for lane in lanes:
        target = lane.with_name(f"{lane.name}.old-{stamp}")
        try:
            lane.rename(target)
        except OSError as exc:
            for original, renamed in moved:
                renamed.rename(original)
            raise WorkshopError(
                f"could not rename {lane} ({exc.strerror}). Close its VS Code window and its terminals, then retry."
            ) from exc
        moved.append((lane, target))
        log.info("ℹ️ kept the old %s as %s", lane.name, target.name)


def make_lane(shop: Workshop, name: str) -> None:
    lane = shop.lane(name)
    make_folder(shop.home)
    copy_folder(shop.clone / "starter", lane,
                leave_out=("__pycache__", "*.pyc", ".pytest_cache", ".ruff_cache", ".venv"))
    init_repository(lane)
    write_settings(shop, name)
    commit_all(lane, "starter")


def find_code() -> Optional[str]:
    """VS Code's command line; its installer does not always put it on the PATH."""
    found = shutil.which("code")
    if found:
        return found
    for root, folder in (("LOCALAPPDATA", "Programs/Microsoft VS Code"), ("ProgramFiles", "Microsoft VS Code")):
        base = os.environ.get(root)
        if base and (candidate := Path(base) / folder / "bin" / "code.cmd").is_file():
            return str(candidate)
    return None


def open_lanes(shop: Workshop) -> None:
    folders = [shop.lane(name) for name in LANES]
    by_hand = "The lanes are ready: open these folders in VS Code yourself: " + ", ".join(map(str, folders))
    code = find_code()
    if code is None:
        raise WorkshopError(f"VS Code was not found. {by_hand}")
    for folder in folders:
        try:
            # no-window-exempt: opens the lane's VS Code window, which is the point
            done = subprocess.run([code, "--new-window", str(folder)], stdin=subprocess.DEVNULL, timeout=60, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise WorkshopError(f"VS Code did not start ({exc}). {by_hand}") from exc
        if done.returncode != 0:
            raise WorkshopError(f"VS Code did not open {folder.name} (exit {done.returncode}). {by_hand}")
