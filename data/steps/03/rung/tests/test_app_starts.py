"""The app starts the way run.bat starts it, and answers on its page and its API."""

import socket
import subprocess
import sys
import time
from pathlib import Path

import httpx

ROOT = Path(__file__).resolve().parent.parent
# How long a slow laptop may take to import the app and open the port.
START_SECONDS = 20


def free_port() -> int:
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def test_the_app_starts_and_answers() -> None:
    port = free_port()
    server = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
        cwd=ROOT,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        creationflags=getattr(subprocess, "CREATE_NO_WINDOW", 0),
    )
    try:
        deadline = time.monotonic() + START_SECONDS
        while True:
            assert server.poll() is None, f"the app stopped: {server.stderr.read().decode()[-2000:]}"
            try:
                page = httpx.get(f"http://127.0.0.1:{port}/", timeout=2)
                break
            except httpx.TransportError:
                assert time.monotonic() < deadline, f"the app did not answer within {START_SECONDS}s"
                time.sleep(0.2)
        assert page.status_code == 200
        assert httpx.get(f"http://127.0.0.1:{port}/api/tools", timeout=2).status_code == 200
    finally:
        server.terminate()
        server.wait(timeout=10)
