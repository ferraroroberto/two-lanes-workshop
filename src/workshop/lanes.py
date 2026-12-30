"""A sandbox on disk: its git history and the VS Code settings that make it lane A or lane B."""
from __future__ import annotations

import json
from pathlib import Path

from src.workshop.shop import ROUND_TITLES, Workshop, WorkshopError, run
from src.workshop.writes import put_text

#: What differs between the lanes, and all that does. Autopilot answers the agent's own
#: questions; "Bypass Approvals" runs tools unasked but waits for the person's answer.
#: Which keys VS Code honours from a workspace: docs/lanes.md.
PERMISSION_LEVEL = {"a": "autopilot", "b": "autoApprove"}
#: The same difference for a Copilot chat, VS Code's default kind, which ignores the level above.
CHAT_MODE = {"a": "autopilot", "b": "interactive"}

#: Kept out of lane commits without adding a file the lane's agent would read. The settings
#: name this laptop's paths, so they stay local too.
GIT_EXCLUDE = "__pycache__/\n*.pyc\n.pytest_cache/\n.ruff_cache/\n.venv/\n.vscode/\n"

#: Used only on a laptop with no git identity of its own. The person's identity, hooks
#: and signing are theirs, and apply in the lanes as everywhere else.
FALLBACK_IDENTITY = {"user.name": "Two Lanes", "user.email": "lanes@two-lanes.invalid"}


def lane_settings(shop: Workshop, name: str) -> dict:
    venv = shop.venv(name)
    scripts = venv / "Scripts"
    return {
        "chat.agent.enabled": True,
        "chat.newSession.defaultMode": "agent",
        "chat.permissions.default": PERMISSION_LEVEL[name],
        "chat.defaultConfiguration": {"mode": CHAT_MODE[name], "approvals": "allowAll"},
        # So `python` in the agent's terminal is the one with the app's packages.
        "terminal.integrated.env.windows": {"VIRTUAL_ENV": str(venv), "PATH": f"{scripts};${{env:PATH}}"},
    }


def write_settings(shop: Workshop, name: str) -> None:
    text = json.dumps(lane_settings(shop, name), indent=2) + "\n"
    put_text(shop.lane(name) / ".vscode" / "settings.json", text)


def git(lane: Path, *args: str) -> str:
    done = run(["git", "-C", str(lane), *args], timeout=120)
    if done.returncode != 0:
        raise WorkshopError(f"git {args[0]} failed in {lane.name}: {(done.stderr or done.stdout).strip()}")
    return done.stdout


def require_lane(shop: Workshop, name: str) -> Path:
    """The lane's folder, only when it has its own repository.

    Without that check git would walk up and act on whatever repository holds the user folder.
    """
    lane = shop.lane(name)
    if not (lane / ".git").is_dir():
        raise WorkshopError(f"lane {name.upper()} of {ROUND_TITLES[shop.day]} is not at {lane}. "
                            f"Run .\\scripts\\open.bat {shop.day} first.")
    return lane


def commit_all(lane: Path, message: str) -> None:
    """Commit everything in the lane; an unchanged lane still gets the commit as a marker."""
    git(lane, "add", "-A")
    git(lane, "commit", "-q", "--allow-empty", "-m", message)


def init_repository(lane: Path) -> None:
    done = run(["git", "init", "-q", str(lane)], timeout=60)
    if done.returncode != 0:
        raise WorkshopError(f"git init failed in {lane.name}: {done.stderr.strip()}")
    git(lane, "symbolic-ref", "HEAD", "refs/heads/main")
    git(lane, "config", "core.autocrlf", "false")
    for key, value in FALLBACK_IDENTITY.items():
        if run(["git", "-C", str(lane), "config", "--get", key], timeout=30).returncode != 0:
            git(lane, "config", key, value)
    put_text(lane / ".git" / "info" / "exclude", GIT_EXCLUDE)
