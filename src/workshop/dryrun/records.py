"""The dry run's records: one folder per run under dryrun/runs/, which git ignores.

The run folder is named by the caller, so every write here checks at run time that it lands
outside the code folders.
"""
from __future__ import annotations

import json
from pathlib import Path
from typing import IO

from src.workshop.shop import CLONE_ROOT, WorkshopError

RUNS = CLONE_ROOT / "dryrun" / "runs"
#: The aging round's frozen apps, each with a vault of its own, beside the runs they came from.
CHECKPOINTS = RUNS / "checkpoints"
CODE_FOLDERS = tuple(CLONE_ROOT / name for name in ("src", "scripts", "data/starter", "data/steps", "data/vault"))


def _outside_code(path: Path) -> Path:
    resolved = path.resolve()
    if any(resolved.is_relative_to(folder) for folder in CODE_FOLDERS):
        raise WorkshopError(f"refusing to write {path}: it is inside a code folder of the clone.")
    return path


def open_record(path: Path) -> IO[str]:
    """A text file to stream a child process's output into."""
    # runtime-write-exempt: refused above when it lands in a code folder
    _outside_code(path.parent).mkdir(parents=True, exist_ok=True)
    # runtime-write-exempt: refused above when it lands in a code folder
    return _outside_code(path).open("w", encoding="utf-8")


def save_text(path: Path, text: str) -> None:
    with open_record(path) as record:
        record.write(text)


def save_json(path: Path, data: dict) -> None:
    """Write through a temporary file, so a run killed mid-write keeps its last good record."""
    partial = path.with_name(path.name + ".partial")
    save_text(partial, json.dumps(data, indent=2, ensure_ascii=False) + "\n")
    partial.replace(_outside_code(path))


def load_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError as exc:
        raise WorkshopError(f"there is no run record at {path}.") from exc
    except ValueError as exc:
        raise WorkshopError(f"{path} is not valid JSON ({exc}).") from exc
    if not isinstance(data, dict):
        raise WorkshopError(f"{path} does not hold a run record.")
    return data
