"""Every file the CLI writes goes through here, and none of it may land in the clone.

The workshop lanes and the typed passwords belong to the participant's own folder.
Refusing at the write is what keeps that true wherever a command is pointed. The one
exception is `selfcheck`'s result file, which the person submits from the clone.
"""
from __future__ import annotations

import shutil
from pathlib import Path

from src.workshop.shop import CLONE_ROOT, WorkshopError


def _outside_the_clone(path: Path) -> Path:
    if path.resolve().is_relative_to(CLONE_ROOT):
        raise WorkshopError(f"refusing to write {path}: it is inside the clone.")
    return path


def make_folder(folder: Path) -> None:
    # runtime-write-exempt: refused above when it is inside the clone
    _outside_the_clone(folder).mkdir(parents=True, exist_ok=True)


def put_bytes(path: Path, data: bytes) -> None:
    make_folder(path.parent)
    # runtime-write-exempt: refused above when it is inside the clone
    _outside_the_clone(path).write_bytes(data)


def put_text(path: Path, text: str) -> None:
    make_folder(path.parent)
    # runtime-write-exempt: refused above when it is inside the clone
    _outside_the_clone(path).write_text(text, encoding="utf-8")


def copy_folder(source: Path, target: Path, *, leave_out: tuple[str, ...]) -> None:
    # runtime-write-exempt: refused above when it is inside the clone
    shutil.copytree(source, _outside_the_clone(target), ignore=shutil.ignore_patterns(*leave_out))


def append_line(path: Path, line: str) -> None:
    """Add one line to a record file, creating it the first time."""
    make_folder(path.parent)
    # runtime-write-exempt: refused above when it is inside the clone
    with _outside_the_clone(path).open("a", encoding="utf-8") as record:
        record.write(line + "\n")
