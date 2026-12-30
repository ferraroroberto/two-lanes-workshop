"""The starter every workshop lane is copied from: its seed, its size, its pins, its launch port.

Its own tests travel with it, in `data/starter/tests`; these cover what the workshop needs from it.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
STARTER = REPO_ROOT / "data" / "starter"
NO_WINDOW = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
# The default opener would send a loopback request through a network proxy.
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))


def _seed() -> dict:
    return json.loads((STARTER / "app" / "seed.json").read_text(encoding="utf-8"))


def _pins(path: Path) -> set[str]:
    lines = path.read_text(encoding="utf-8").splitlines()
    return {line.strip() for line in lines if line.strip() and not line.startswith("#")}


def _free_ports(count: int) -> list[int]:
    sockets = [socket.socket() for _ in range(count)]
    for sock in sockets:
        sock.bind(("127.0.0.1", 0))
    ports = [sock.getsockname()[1] for sock in sockets]
    for sock in sockets:
        sock.close()
    return ports


def _start(args: list[str], env: dict[str, str]) -> subprocess.Popen[bytes]:
    return subprocess.Popen(
        [sys.executable, "-m", "app.main", *args], cwd=STARTER,
        env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1", **env},
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        creationflags=NO_WINDOW,
    )


def _tools_on(port: int, process: subprocess.Popen[bytes]) -> list[dict]:
    deadline = time.monotonic() + 30
    while True:
        assert process.poll() is None, f"the app for port {port} exited with {process.returncode}"
        try:
            with OPENER.open(f"http://127.0.0.1:{port}/api/tools", timeout=5) as response:
                return json.load(response)
        except OSError:
            assert time.monotonic() < deadline, f"nothing answered on port {port} within 30s"
            time.sleep(0.2)


def test_seed_matches_what_the_steps_need() -> None:
    seed = _seed()
    tools, members = seed["tools"], seed["members"]
    assert len(tools) == 12
    assert [tool["id"] for tool in tools] == list(range(1, 13))
    assert sum(tool["value_eur"] > 100 for tool in tools) == 4
    assert {tool["status"] for tool in tools} == {"available"}
    assert sorted(member["tier"] for member in members) == ["basic", "basic", "plus", "plus"]


def test_main_stays_small() -> None:
    assert len((STARTER / "app" / "main.py").read_text(encoding="utf-8").splitlines()) <= 80


def test_starter_pins_match_the_repo_pins() -> None:
    assert _pins(STARTER / "requirements.txt") <= _pins(REPO_ROOT / "requirements.txt")


def test_two_copies_run_side_by_side_on_the_ports_given_at_launch() -> None:
    by_argument, by_variable = _free_ports(2)
    processes = []
    try:
        processes.append(_start(["--port", str(by_argument)], env={}))
        processes.append(_start([], env={"APP_PORT": str(by_variable)}))
        for port, process in zip((by_argument, by_variable), processes):
            assert len(_tools_on(port, process)) == 12
    finally:
        for process in processes:
            process.terminate()
        for process in processes:
            process.wait(timeout=30)
