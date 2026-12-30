"""Where everything is, and what every command shares: exit codes, errors, child processes."""
from __future__ import annotations

import os
import subprocess
import sys
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Optional

CLONE_ROOT = Path(__file__).resolve().parents[2]
LANES = ("a", "b")
#: The day's two rounds, in the order they are opened; each holds both workshop lanes.
ROUNDS = ("day1", "day180")
#: Rounds that come sealed in the vault. Day 1 is made from `data/starter/`, which the clone already shows.
SEALED_ROUNDS = ("day180",)
ROUND_TITLES = {"day1": "Day 1", "day180": "Day 180"}
#: Steps from this one on are worked in the Day 180 round, as is the final judge.
DAY180_FIRST_STEP = 4
EXIT_NOT_CONFIRMED = 3
NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0


class WorkshopError(Exception):
    """A command cannot go on; the message is what the participant reads."""


@dataclass(frozen=True)
class Workshop:
    """The clone, the participant's folder with the rounds in it, and the folder kept out of reach.

    `keep` holds the typed passwords and the downloaded packages. It is never the participant's
    folder or one of its parents, so no agent opened in a sandbox finds it by walking up.
    """

    clone: Path
    home: Path
    keep: Path
    day: str = ROUNDS[0]

    def in_round(self, day: str) -> "Workshop":
        if day not in ROUNDS:
            raise WorkshopError(f"there is no round {day!r}; the rounds are {' and '.join(ROUNDS)}.")
        return replace(self, day=day)

    def for_step(self, label: str) -> "Workshop":
        """The round a step is worked in: Day 1 up to the step before Day 180's first, then Day 180."""
        early = label.isdigit() and int(label) < DAY180_FIRST_STEP
        return self.in_round(ROUNDS[0] if early else ROUNDS[1])

    @property
    def round_folder(self) -> Path:
        return self.home / self.day

    def lane(self, name: str) -> Path:
        """A sandbox: one workshop lane of this round."""
        return self.round_folder / name.upper()

    def venv(self, name: str) -> Path:
        """The sandbox's own environment, where the starter's `run.bat` looks first."""
        return self.lane(name) / ".venv"

    @property
    def keys(self) -> Path:
        return self.keep / "keys.json"

    @property
    def wheels(self) -> Path:
        """The app's packages, downloaded once by `setup`, so opening a round needs no network."""
        return self.keep / "wheels"


def default_workshop() -> Workshop:
    return Workshop(clone=CLONE_ROOT, home=Path.home() / "two-lanes", keep=_application_folder())


def _application_folder() -> Path:
    local = os.environ.get("LOCALAPPDATA")
    if local:
        return Path(local) / "two-lanes"
    data = os.environ.get("XDG_DATA_HOME")
    return (Path(data) if data else Path.home() / ".local" / "share") / "two-lanes"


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
