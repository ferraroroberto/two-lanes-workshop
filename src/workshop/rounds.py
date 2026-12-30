"""`workshop open` and `workshop reset`: the rounds on the participant's disk.

A round's folder holds its two sandboxes, `A/` and `B/`, and its `GUIDE.md`, and nothing else.
It appears whole or not at all: it is made in a hidden folder beside it and renamed into place
only once complete, so a wrong password or a broken zip leaves nothing behind.
"""
from __future__ import annotations

import logging
import os
import shutil
import subprocess
import time
from pathlib import Path
from typing import Optional

from src.workshop.lanes import (
    GIT_EXCLUDE,
    commit_all,
    git,
    init_repository,
    require_lane,
    write_settings,
)
from src.workshop.setup_command import ensure_venv, refuse_inside_clone
from src.workshop.shop import (
    LANES,
    ROUND_TITLES,
    ROUNDS,
    SEALED_ROUNDS,
    Workshop,
    WorkshopError,
    run,
)
from src.workshop.vault import Ask, ask_password, entry_parts, unlock
from src.workshop.writes import (
    copy_folder,
    make_folder,
    move_folder,
    put_bytes,
    put_text,
    remove_folder,
)

log = logging.getLogger("workshop")

#: The commit each Day 180 sandbox opens at, and the one `reset` goes back to.
AGED_TAG = "day-180"
_LEFT_OUT = ("__pycache__", "*.pyc", ".pytest_cache", ".ruff_cache", ".venv")


def open_round(shop: Workshop, day: str, *, open_windows: bool = True, ask: Ask = ask_password) -> int:
    refuse_inside_clone(shop)
    shop = shop.in_round(day)
    title = ROUND_TITLES[day]
    if not any(shop.wheels.glob("*.whl")):
        raise WorkshopError("the app's packages are not downloaded yet. Run .\\setup.bat first, with the network.")
    if shop.round_folder.exists():
        log.info("ℹ️ %s is already open at %s", title, shop.round_folder)
    else:
        make_round(shop, ask=ask)
        log.info("✅ %s: %s", title, shop.round_folder)
    for name in LANES:
        requirements = shop.lane(name) / "requirements.txt"
        if not requirements.is_file():
            raise WorkshopError(f"lane {name.upper()} of {title} has no requirements.txt to install from.")
        ensure_venv(shop.venv(name), requirements, wheels=shop.wheels)
        write_settings(shop, name)
    if open_windows:
        open_lanes(shop)
        log.info("ℹ️ In each window, trust the folder, or the agent stays off: press 'Restricted Mode' in the "
                 "bottom bar, then 'Trust'.")
    return 0


def make_round(shop: Workshop, *, ask: Ask = ask_password) -> None:
    """The round's folder, whole: unsealed from the vault, or made from the starter."""
    title = ROUND_TITLES[shop.day]
    files: Optional[dict[str, bytes]] = None
    if shop.day in SEALED_ROUNDS:
        files = unlock(shop.clone / "data" / "vault" / f"{shop.day}.zip", shop.keys, ask=ask,
                       prompt=f"Password from the {title} slide: ")
        _check_sealed(files, f"{shop.day}.zip")
    staging = shop.home / f".opening-{shop.day}"
    remove_folder(staging)
    try:
        for name in LANES:
            target = staging / name.upper()
            if files is None:
                make_sandbox(shop.clone, target)
            else:
                unpack_lane(files, name.upper(), target)
        put_bytes(staging / "GUIDE.md", (shop.clone / "data" / "steps" / "rounds" / f"{shop.day}.md").read_bytes())
        move_folder(staging, shop.round_folder)
    except OSError as exc:
        remove_folder(staging)
        raise WorkshopError(f"{title} could not be put in place ({exc}). Nothing was left on disk; "
                            "close what uses the folder and retry.") from exc
    except BaseException:
        remove_folder(staging)
        raise


def make_sandbox(clone: Path, folder: Path) -> None:
    """A copy of the starter with its own git repository and one commit, `starter`."""
    copy_folder(clone / "data" / "starter", folder, leave_out=_LEFT_OUT)
    init_repository(folder)
    commit_all(folder, "starter")


def _check_sealed(files: dict[str, bytes], zip_name: str) -> None:
    """Every entry sits under A/ or B/, and both carry a git history. Checked before anything is written."""
    lanes = {name.upper() for name in LANES}
    for entry in files:
        parts = entry_parts(entry)
        if len(parts) < 2 or parts[0] not in lanes:
            raise WorkshopError(f"{zip_name} holds {entry!r}, outside A/ and B/. Nothing was changed.")
    for lane in sorted(lanes):
        if f"{lane}/.git/HEAD" not in files:
            raise WorkshopError(f"{zip_name} has no git history for lane {lane}. Nothing was changed.")


def unpack_lane(files: dict[str, bytes], prefix: str, target: Path) -> None:
    for entry, data in files.items():
        parts = entry_parts(entry)
        if parts[0] == prefix:
            put_bytes(target.joinpath(*parts[1:]), data)
    # A zip keeps no empty folders, and git needs these two even when they hold nothing.
    for folder in ("objects", "refs"):
        make_folder(target / ".git" / folder)
    put_text(target / ".git" / "info" / "exclude", GIT_EXCLUDE)
    if run(["git", "-C", str(target), "rev-parse", "-q", "--verify", "HEAD"], timeout=60).returncode != 0:
        raise WorkshopError(f"lane {prefix}'s git history did not open whole. Nothing was left on disk.")


def reset_lane(shop: Workshop, name: str) -> int:
    """Put a Day 180 sandbox back at its aged commit, keeping what was there on a branch."""
    shop = shop.in_round(ROUNDS[-1])
    lane = require_lane(shop, name)
    found = run(["git", "-C", str(lane), "rev-parse", "-q", "--verify", f"refs/tags/{AGED_TAG}"], timeout=60)
    if found.returncode != 0:
        raise WorkshopError(f"lane {name.upper()} of Day 180 has no commit tagged {AGED_TAG} to go back to.")
    saved = f"before-reset-{time.strftime('%Y%m%d-%H%M%S')}"
    commit_all(lane, saved)
    git(lane, "branch", saved)
    git(lane, "reset", "-q", "--hard", AGED_TAG)
    # Not -x: the sandbox's .venv and settings are ignored, and stay.
    git(lane, "clean", "-q", "-fd")
    log.info("✅ lane %s of Day 180 is back at %s; what was there is kept on the branch '%s'",
             name.upper(), AGED_TAG, saved)
    return 0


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
    by_hand = "The sandboxes are ready: open these folders in VS Code yourself: " + ", ".join(map(str, folders))
    code = find_code()
    if code is None:
        raise WorkshopError(f"VS Code was not found. {by_hand}")
    for folder in folders:
        try:
            # no-window-exempt: opens the sandbox's VS Code window, which is the point
            done = subprocess.run([code, "--new-window", str(folder)], stdin=subprocess.DEVNULL, timeout=60, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise WorkshopError(f"VS Code did not start ({exc}). {by_hand}") from exc
        if done.returncode != 0:
            raise WorkshopError(f"VS Code did not open {folder.name} (exit {done.returncode}). {by_hand}")
