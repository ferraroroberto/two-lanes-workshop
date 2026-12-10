"""Where everything is, and what every command shares: exit codes, errors, child processes."""
from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

CLONE_ROOT = Path(__file__).resolve().parents[2]
LANES = ("a", "b")
EXIT_NOT_CONFIRMED = 3
NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


class WorkshopError(Exception):
    """A command cannot go on; the message is what the participant reads."""


@dataclass(frozen=True)
class Workshop:
    """The clone and the participant's own folder, which holds the workshop lanes."""

    clone: Path
    home: Path

    def lane(self, name: str) -> Path:
        return self.home / f"lane-{name}"

    @property
    def venv(self) -> Path:
        """The lanes' environment: beside them, where the starter's `run.bat` looks."""
        return self.home / ".venv"

    @property
    def keys(self) -> Path:
        """The vault passwords: outside both lanes and outside the clone."""
        return self.home / ".keys"


def default_workshop() -> Workshop:
    return Workshop(clone=CLONE_ROOT, home=Path.home() / "two-lanes")


def venv_python(venv: Path) -> Path:
    return venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")


def run(args: list[str], *, timeout: float, cwd: Optional[Path] = None,
        capture: bool = True) -> subprocess.CompletedProcess[str]:
    """Run a program without a console window; `capture=False` lets its output through."""
    try:
        return subprocess.run(
            args, cwd=cwd, stdin=subprocess.DEVNULL, capture_output=capture, text=True,
            encoding="utf-8", errors="replace", creationflags=NO_WINDOW, timeout=timeout, check=False,
        )
    except FileNotFoundError as exc:
        raise WorkshopError(f"{args[0]} was not found. Is it installed and on the PATH?") from exc
    except subprocess.TimeoutExpired as exc:
        raise WorkshopError(f"{Path(args[0]).name} did not finish within {timeout:.0f} s.") from exc
