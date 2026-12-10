"""The gate runs every stage and ends with a `GATE-RESULT: PASS|FAIL` stdout line.

A pipeline reports its last command's status, so `verify-before-ship.ps1 | tail`
hands the caller `tail`'s 0 and a red gate reads green. The verdict line is the
part a pipe cannot rewrite. The helper block in the gate (between the
`gate-verdict` markers) is run for real over a captured stdout; the whole script
is run for the paths that need no stage to pass.
"""
from __future__ import annotations

import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

REPO_ROOT = Path(__file__).resolve().parent.parent
GATE = REPO_ROOT / "scripts" / "verify-before-ship.ps1"
POWERSHELL = Path(os.environ.get("SystemRoot", "")) / "System32" / "WindowsPowerShell" / "v1.0" / "powershell.exe"

windows_only = pytest.mark.skipif(sys.platform != "win32", reason="the gate is a Windows PowerShell script")


def _gate_text() -> str:
    return GATE.read_text(encoding="utf-8").replace("\r\n", "\n")


def _verdict_block() -> str:
    match = re.search(r"# gate-verdict:begin\n(.*?)# gate-verdict:end", _gate_text(), re.DOTALL)
    assert match, "the gate lost its gate-verdict block"
    return match.group(1)


def _run(args: list[str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [str(POWERSHELL), "-NoProfile", "-NonInteractive", "-ExecutionPolicy", "Bypass", *args],
        capture_output=True, text=True, encoding="utf-8", errors="replace",
        stdin=subprocess.DEVNULL, creationflags=subprocess.CREATE_NO_WINDOW, timeout=120,
    )


def _run_stages(stages: str) -> subprocess.CompletedProcess[str]:
    script = f'$ErrorActionPreference = "Stop"\n{_verdict_block()}\n{stages}\nComplete-Gate 0\n'
    return _run(["-Command", script])


def _last_line(run: subprocess.CompletedProcess[str]) -> str:
    lines = [line.rstrip() for line in run.stdout.splitlines() if line.strip()]
    assert lines, f"nothing on stdout; stderr={run.stderr!r}"
    return lines[-1]


def _gate_copy(root: Path) -> Path:
    scripts = root / "scripts"
    scripts.mkdir()
    shutil.copy2(GATE, scripts / GATE.name)
    return scripts / GATE.name


@windows_only
def test_all_green_ends_with_pass_and_exits_zero() -> None:
    run = _run_stages('Invoke-Stage "ok" { cmd /c exit 0 }')
    assert run.returncode == 0, run.stdout
    assert "[PASS] ok" in run.stdout
    assert _last_line(run) == "GATE-RESULT: PASS"


@windows_only
def test_a_failed_stage_does_not_stop_the_later_ones() -> None:
    run = _run_stages(
        'Invoke-Stage "unsure" { cmd /c exit 3 }\n'
        'Invoke-Stage "bad" { cmd /c exit 7 }\n'
        'Invoke-Stage "later" { cmd /c exit 0 }'
    )
    assert run.returncode == 7, run.stdout
    assert "[PASS] later" in run.stdout
    assert _last_line(run) == "GATE-RESULT: FAIL"


@windows_only
@pytest.mark.parametrize("body", ["cmd /c exit 3", "$null = 1"], ids=["exit-3", "no-exit-code"])
def test_not_confirmed_fails_with_exit_three(body: str) -> None:
    run = _run_stages(f'Invoke-Stage "unsure" {{ {body} }}')
    assert run.returncode == 3, run.stdout
    assert "NOT CONFIRMED" in run.stdout
    assert _last_line(run) == "GATE-RESULT: FAIL"


@windows_only
def test_a_stage_that_throws_is_reported_and_the_run_goes_on() -> None:
    run = _run_stages('Invoke-Stage "boom" { throw "kaput" }\nInvoke-Stage "later" { cmd /c exit 0 }')
    assert run.returncode == 1, run.stdout
    assert "kaput" in run.stdout
    assert "[PASS] later" in run.stdout
    assert _last_line(run) == "GATE-RESULT: FAIL"


@windows_only
def test_missing_venv_ends_with_fail(tmp_path: Path) -> None:
    run = _run(["-File", str(_gate_copy(tmp_path))])
    assert run.returncode == 1, run.stdout
    assert ".venv not found" in run.stdout
    assert _last_line(run) == "GATE-RESULT: FAIL"


def test_every_exit_goes_through_the_verdict() -> None:
    outside = _gate_text().replace(_verdict_block(), "")
    assert re.search(r"^\s*exit\s+\S", outside, re.MULTILINE) is None, "exit through Complete-Gate, not directly"
    assert _gate_text().rstrip().endswith("Complete-Gate 0"), "the pass path must end on its verdict"


def test_gate_is_ascii_for_windows_powershell_5_1() -> None:
    """Windows PowerShell 5.1 reads a BOM-less file as ANSI."""
    _gate_text().encode("ascii")
