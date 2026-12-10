"""`workshop rung N`: copy a step's rung templates into lane B, never over the person's own file."""
from __future__ import annotations

import logging
from pathlib import Path

from src.workshop.lanes import require_lane
from src.workshop.shop import Workshop, WorkshopError
from src.workshop.writes import put_bytes

log = logging.getLogger("workshop")


def copy_rung(shop: Workshop, step: int) -> int:
    source = shop.clone / "steps" / f"{step:02d}" / "rung"
    templates = sorted(p for p in source.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    if not templates:
        raise WorkshopError(f"this clone has no rung templates for step {step}. Try `git pull`.")
    lane = require_lane(shop, "b")
    for template in templates:
        relative = template.relative_to(source)
        _place(template.read_bytes(), lane / relative, relative.as_posix())
    return 0


def _same(first: bytes, second: bytes) -> bool:
    """Equal apart from line endings, which an editor or git may rewrite."""
    return first.replace(b"\r\n", b"\n") == second.replace(b"\r\n", b"\n")


def _place(template: bytes, target: Path, shown: str) -> None:
    if target.is_dir():
        raise WorkshopError(f"{shown} is a folder in lane B but a file in the template. Rename the folder and retry.")
    if not target.exists():
        put_bytes(target, template)
        log.info("✅ added %s", shown)
        return
    if _same(target.read_bytes(), template):
        log.info("ℹ️ %s is already up to date", shown)
        return
    # The first free `.new` name, so an edited earlier copy is kept as well.
    number = 1
    while True:
        beside = target.with_name(f"{target.name}.new{number if number > 1 else ''}")
        if not beside.exists():
            put_bytes(beside, template)
            break
        if beside.is_file() and _same(beside.read_bytes(), template):
            break
        number += 1
    log.warning("⚠️ kept your %s; the new template is beside it as %s", shown, beside.name)
