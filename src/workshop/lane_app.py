"""Run a workshop lane's app on its own port and talk to it, for `bug`, the judge and `selfcheck`.

Each start is a fresh process, so it begins from the seed data whatever the
participant's own copy, if one is running, has been through. One app keeps one connection to
itself: the readiness poll, the page check and a judged test all ride it, so a judge pass opens
one loopback connection per app and not one per request.
"""
from __future__ import annotations

import json
import logging
import os
import socket
import struct
import subprocess
import sys
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Any, Optional

import httpx

from src.workshop.shop import NO_WINDOW

REQUEST_TIMEOUT_S = 5
# httpx logs every request at INFO; the judge makes hundreds, and the person at the keyboard reads this output.
logging.getLogger("httpx").setLevel(logging.WARNING)
#: Readiness polls wait this long at first and back off to the cap, so a slow start costs few attempts.
_POLL_FIRST_S, _POLL_CAP_S = 0.05, 0.5
#: Closing the client resets the connection instead of ending it politely. A polite close parks the
#: client's port in TIME_WAIT for minutes, and a full judge pass starts a hundred apps; those parked
#: ports are what drained the machine's dynamic range. The app is stopped right after, so nothing is lost.
_ABORT_ON_CLOSE = [(socket.SOL_SOCKET, socket.SO_LINGER, struct.pack("ii", 1, 0))]


class DidNotStart(Exception):
    """The lane's app never answered; the message is its last words."""


@dataclass(frozen=True)
class Reply:
    """`status` is None when the app did not answer at all."""

    status: Optional[int]
    text: str

    @property
    def data(self) -> Any:
        """The JSON body, or None when it is not JSON."""
        try:
            return json.loads(self.text)
        except ValueError:
            return None


def _lane_env() -> dict[str, str]:
    """This process's environment without PYTHONPATH: a lane's app imports from its own folder and its Python."""
    env = {name: value for name, value in os.environ.items() if name != "PYTHONPATH"}
    return {**env, "PYTHONDONTWRITEBYTECODE": "1"}


class LaneApp:
    def __init__(self, folder: Path, python: Path, start_timeout: float = 30, port: int = 0) -> None:
        """`port` 0 takes a free one at each start."""
        self.folder = folder
        self.python = python if python.is_file() else Path(sys.executable)
        self.start_timeout = start_timeout
        self.port = port
        self._wanted_port = port
        self._process: Optional[subprocess.Popen[bytes]] = None
        self._client: Optional[httpx.Client] = None

    @property
    def client(self) -> httpx.Client:
        """The app's one keep-alive client, made on first use and closed when the app stops."""
        if self._client is None:
            # trust_env off: a network proxy must not see a loopback request.
            self._client = httpx.Client(
                base_url=f"http://127.0.0.1:{self.port}", timeout=REQUEST_TIMEOUT_S, trust_env=False,
                transport=httpx.HTTPTransport(socket_options=_ABORT_ON_CLOSE),
            )
        return self._client

    def request(self, method: str, path: str, body: Optional[dict] = None) -> Reply:
        try:
            response = self.client.request(method, path, json=body, follow_redirects=True)
        except httpx.HTTPError as exc:
            return Reply(None, str(exc))
        return Reply(response.status_code, response.content.decode("utf-8", "replace"))

    def __enter__(self) -> "LaneApp":
        if not self._wanted_port:
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                self.port = probe.getsockname()[1]
        with tempfile.TemporaryFile() as errors:
            self._process = subprocess.Popen(
                [str(self.python), "-m", "uvicorn", "app.main:app", "--port", str(self.port)],
                cwd=self.folder, env=_lane_env(),
                stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=errors, creationflags=NO_WINDOW,
            )
            try:
                if self._answers():
                    return self
            except BaseException:  # Ctrl+C while waiting: `__exit__` has not been reached yet
                self._stop()
                raise
            self._stop()
            errors.seek(0)
            lines = errors.read().decode("utf-8", "replace").strip().splitlines()
        raise DidNotStart(lines[-1] if lines else "no answer and no error message")

    def _answers(self) -> bool:
        deadline = time.monotonic() + self.start_timeout
        pause = _POLL_FIRST_S
        # request-budget-exempt: a bounded wait for one app to start, with someone waiting on it
        while self._process is not None and self._process.poll() is None and time.monotonic() < deadline:
            if self.request("GET", "/api/tools").status is not None:
                return True
            time.sleep(pause)
            pause = min(pause * 2, _POLL_CAP_S)
        return False

    def __exit__(self, kind: Optional[type[BaseException]], value: Optional[BaseException],
                 trace: Optional[TracebackType]) -> None:
        self._stop()

    def _stop(self) -> None:
        if self._client is not None:
            self._client.close()
            self._client = None
        if self._process is None:
            return
        self._process.terminate()
        try:
            self._process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait(timeout=10)
        self._process = None
