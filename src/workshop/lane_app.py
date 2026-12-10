"""Run a workshop lane's app on its own port and talk to it, for `bug`, the judge and `selfcheck`.

Each start is a fresh process, so it begins from the seed data whatever the
participant's own copy, if one is running, has been through.
"""
from __future__ import annotations

import json
import os
import socket
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from dataclasses import dataclass
from pathlib import Path
from types import TracebackType
from typing import Any, Optional

from src.workshop.shop import NO_WINDOW

# The default opener would send a loopback request through a network proxy.
_OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
_REQUEST_TIMEOUT_S = 5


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


class LaneApp:
    def __init__(self, folder: Path, python: Path, start_timeout: float = 30, port: int = 0) -> None:
        """`port` 0 takes a free one at each start."""
        self.folder = folder
        self.python = python if python.is_file() else Path(sys.executable)
        self.start_timeout = start_timeout
        self.port = port
        self._wanted_port = port
        self._process: Optional[subprocess.Popen[bytes]] = None

    def request(self, method: str, path: str, body: Optional[dict] = None) -> Reply:
        request = urllib.request.Request(
            f"http://127.0.0.1:{self.port}{path}", method=method,
            data=None if body is None else json.dumps(body).encode("utf-8"),
            headers={} if body is None else {"Content-Type": "application/json"},
        )
        try:
            with _OPENER.open(request, timeout=_REQUEST_TIMEOUT_S) as response:
                return Reply(response.status, response.read().decode("utf-8", "replace"))
        except urllib.error.HTTPError as exc:
            return Reply(exc.code, exc.read().decode("utf-8", "replace"))
        except OSError as exc:
            return Reply(None, str(exc))

    def __enter__(self) -> "LaneApp":
        if not self._wanted_port:
            with socket.socket() as probe:
                probe.bind(("127.0.0.1", 0))
                self.port = probe.getsockname()[1]
        with tempfile.TemporaryFile() as errors:
            self._process = subprocess.Popen(
                [str(self.python), "-m", "uvicorn", "app.main:app", "--port", str(self.port)],
                cwd=self.folder, env={**os.environ, "PYTHONDONTWRITEBYTECODE": "1"},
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
        # request-budget-exempt: a bounded wait for one app to start, with someone waiting on it
        while self._process is not None and self._process.poll() is None and time.monotonic() < deadline:
            if self.request("GET", "/api/tools").status is not None:
                return True
            time.sleep(0.2)
        return False

    def __exit__(self, kind: Optional[type[BaseException]], value: Optional[BaseException],
                 trace: Optional[TracebackType]) -> None:
        self._stop()

    def _stop(self) -> None:
        if self._process is None:
            return
        self._process.terminate()
        try:
            self._process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            self._process.kill()
            self._process.wait(timeout=10)
        self._process = None
