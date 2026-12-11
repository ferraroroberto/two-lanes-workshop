"""Every file the CLI writes goes through here, and none of it may land in the clone.

The rounds belong to the participant's own folder, the typed passwords to a folder of their own.
Refusing at the write is what keeps that true wherever a command is pointed. The one
exception is `selfcheck`'s result file, which the person submits from the clone.
"""
from __future__ import annotations

import os
import shutil
import stat
import sys
from collections.abc import Callable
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


def move_folder(source: Path, target: Path) -> None:
    """Put a finished folder in place in one rename, so a half-made one is never seen there."""
    # runtime-write-exempt: refused above when either end is inside the clone
    _outside_the_clone(source).rename(_outside_the_clone(target))


def remove_folder(folder: Path) -> None:
    """Take away a folder this CLI made and could not finish; a missing one is fine."""
    target = _outside_the_clone(folder)
    if not target.exists():
        return
    # git marks its object files read-only, and Windows will not delete those as they are.
    if sys.version_info >= (3, 12):
        # runtime-write-exempt: refused above when it is inside the clone
        shutil.rmtree(target, onexc=_writable_again)
    else:
        # runtime-write-exempt: refused above when it is inside the clone
        shutil.rmtree(target, onerror=_writable_again)


def _writable_again(function: Callable[[str], object], path: str, _error: object) -> None:
    os.chmod(path, stat.S_IWRITE)
    function(path)
