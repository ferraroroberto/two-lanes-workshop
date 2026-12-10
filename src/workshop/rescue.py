"""`workshop rescue N`: put lane B at the start of step N, keeping the broken state in its git.

Lane A is never touched.
"""
from __future__ import annotations

import logging
from pathlib import Path, PurePosixPath

from src.workshop.lanes import commit_all, git, require_lane, write_settings
from src.workshop.shop import Workshop, WorkshopError
from src.workshop.vault import Ask, ask_password, unlock
from src.workshop.writes import put_bytes

log = logging.getLogger("workshop")

#: Step 1 starts from the starter and nothing comes after step 7.
FIRST, LAST = 2, 7


def rescue(shop: Workshop, step: int, *, ask: Ask = ask_password) -> int:
    if not FIRST <= step <= LAST:
        raise WorkshopError(f"there is a rescue for steps {FIRST} to {LAST}; step 1 starts from the starter.")
    lane = require_lane(shop, "b")
    previous = step - 1
    # Opened and checked first, so a wrong password or a bad zip leaves the lane as it was.
    files = unlock(
        shop.clone / "vault" / f"rescue-{step:02d}.zip", shop.keys, ask=ask,
        prompt=f"Password from the step {previous} slide: ",
        same_password_as=(f"judge-{previous:02d}.zip",),
    )
    if not files:
        raise WorkshopError(f"rescue-{step:02d}.zip is empty; lane B was not touched.")
    targets = [(_inside(lane, name), data) for name, data in files.items()]

    broken = f"broken-before-step-{step}"
    commit_all(lane, broken)
    log.info("ℹ️ saved lane B as it was in the commit '%s'", broken)
    try:
        git(lane, "rm", "-r", "-q", "--ignore-unmatch", ".")
        for target, data in targets:
            put_bytes(target, data)
        write_settings(shop, "b")
    except OSError as exc:
        raise WorkshopError(
            f"lane B is half restored ({exc}). Your work is safe in '{broken}'. "
            "Close what is using the folder and run the rescue again."
        ) from exc
    commit_all(lane, f"rescue-{step}")
    log.info("✅ lane B is at the start of step %d", step)
    return 0


def _inside(lane: Path, name: str) -> Path:
    """Where a zip entry lands; one that would leave the lane or touch its git is refused."""
    parts = PurePosixPath(name).parts
    unsafe = (
        not parts or name.startswith("/") or "\\" in name
        or any(part == ".." or ":" in part or part.lower() == ".git" for part in parts)
    )
    if unsafe:
        raise WorkshopError(f"the rescue zip holds a path that is not allowed: {name!r}. Lane B was not touched.")
    return lane.joinpath(*parts)
