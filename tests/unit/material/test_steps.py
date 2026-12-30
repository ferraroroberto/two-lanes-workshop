"""Every step folder: complete, consistent with the API contract, and its rung templates working."""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from src.workshop.shop import CLONE_ROOT, NO_WINDOW

STEPS = CLONE_ROOT / "data" / "steps"
NUMBERS = range(1, 8)
LANGUAGES = ("es", "en")
INSTRUCTIONS = Path(".github") / "copilot-instructions.md"
ENDPOINT = re.compile(r"\b(GET|POST|PUT|PATCH|DELETE) (/[\w/{}-]*)")
# Read in one minute: a rung's instruction lines, and each rung document.
ADDITION_LINES, DOC_LINES = 15, 40
SLIDE_TEXTS = ("title", "change_request", "rung.name", "rung.why", "debrief")


def _folder(step: int) -> Path:
    return STEPS / f"{step:02d}"


def _read(path: Path) -> str:
    return path.read_text(encoding="utf-8")


def _contract_section(step: int) -> str:
    contract = _read(CLONE_ROOT / "docs" / "api-contract.md")
    start = contract.index(f"\n## Step {step}:")
    end = contract.find("\n## ", start + 1)
    return contract[start:end if end != -1 else None]


def _endpoints(text: str) -> set[str]:
    return {f"{method} {path}" for method, path in ENDPOINT.findall(text)}


def _fenced(text: str) -> list[str]:
    return text.split("```markdown\n", 1)[1].split("\n```", 1)[0].splitlines()


@pytest.mark.parametrize("step", NUMBERS)
def test_every_step_folder_holds_every_file(step: int) -> None:
    folder = _folder(step)
    expected = ["change-request.es.md", "change-request.en.md", "prompt-a.es.md", "prompt-b.es.md", "slide.json",
                "answer-card.es.md", "answer-card.en.md"]
    expected += ["rung-addition.md"] if step > 1 else []
    assert [name for name in expected if not (folder / name).is_file()] == []
    assert (folder / "rung" / INSTRUCTIONS).is_file()


@pytest.mark.parametrize("step", NUMBERS)
def test_every_slide_has_every_text_in_both_languages(step: int) -> None:
    slide = json.loads(_read(_folder(step) / "slide.json"))

    assert slide["step"] == step
    for key in SLIDE_TEXTS:
        texts = slide
        for part in key.split("."):
            texts = texts.get(part, {})
        missing = [language for language in LANGUAGES if not str(texts.get(language, "")).strip()]
        assert missing == [], f"step {step} slide.json: {key} has no text in {missing}"
    for language in LANGUAGES:
        opening = _read(_folder(step) / f"change-request.{language}.md").split("\n\n")[0]
        assert slide["change_request"][language] == opening


@pytest.mark.parametrize("step", NUMBERS)
def test_prompts_carry_the_change_request_verbatim(step: int) -> None:
    request = _read(_folder(step) / "change-request.es.md")

    assert _read(_folder(step) / "prompt-a.es.md") == request
    prompt_b = _read(_folder(step) / "prompt-b.es.md")
    assert request.rstrip("\n") in prompt_b and prompt_b != request


@pytest.mark.parametrize("step", range(2, 8))
def test_lane_b_opens_every_step_from_2_with_the_grill(step: int) -> None:
    # Without this first line the agent skips the question round, and the rules the request
    # leaves open are guessed silently, as lane A guesses them.
    first_line = _read(_folder(step) / "prompt-b.es.md").splitlines()[0]
    assert first_line.startswith("Sigue prompts/grill.md")


def test_the_bug_step_asks_lane_b_for_a_failing_test_before_the_fix() -> None:
    # Step 6 teaches "reproduce first, then fix". The grill line alone asks for a spec and a
    # build, which would leave the step's own lesson out of the prompt.
    lead = _read(_folder(6) / "prompt-b.es.md").split(_read(_folder(6) / "change-request.es.md").rstrip("\n"))[0]
    assert "un test que lo reproduzca" in lead and lead.index("falla") < lead.index("arréglalo")


def test_step_6_names_the_tool_as_the_app_does() -> None:
    seed = json.loads(_read(STEPS.parent / "starter" / "app" / "seed.json"))
    tools = [tool["name"] for tool in seed["tools"]]
    for language in LANGUAGES:
        request = _read(_folder(6) / f"change-request.{language}.md")
        assert any(tool in request for tool in tools), f"step 6 ({language}) names no tool of the app"


@pytest.mark.parametrize("step", NUMBERS)
def test_change_requests_name_exactly_the_contract_endpoints(step: int) -> None:
    expected = _endpoints(_contract_section(step))
    for language in LANGUAGES:
        named = _endpoints(_read(_folder(step) / f"change-request.{language}.md"))
        assert named == expected, f"step {step} ({language})"


@pytest.mark.parametrize("step", NUMBERS)
def test_rung_templates_fit_in_a_minute_of_reading(step: int) -> None:
    for document in (_folder(step) / "rung").rglob("*.md"):
        assert len(_read(document).splitlines()) <= DOC_LINES, document.relative_to(STEPS)
    if step > 1:
        assert len(_fenced(_read(_folder(step) / "rung-addition.md"))) <= ADDITION_LINES


@pytest.mark.parametrize("step", NUMBERS[1:])
def test_each_rung_adds_to_the_instructions_before_it(step: int) -> None:
    before = _read(_folder(step - 1) / "rung" / INSTRUCTIONS).splitlines()
    after = _read(_folder(step) / "rung" / INSTRUCTIONS).splitlines()
    added = [line for line in _fenced(_read(_folder(step) / "rung-addition.md")) if line.strip()]

    kept = [line for line in before if "(step " not in line]
    assert [line for line in kept if line not in after] == [], "a rung removed an earlier line"
    assert [line for line in added if line not in after] == [], "rung-addition.md differs from the full file"
    assert [line for line in after if line not in before and line.strip() and line not in added] == []


# --- the rung templates that run: lane B's gate (step 3) and its ratchet (step 5) ---

windows_only = pytest.mark.skipif(sys.platform != "win32", reason="gate.bat is a Windows batch file")


def _lane_b(tmp_path: Path, *steps: int) -> Path:
    """The starter with the named steps' rungs copied in, as lane B has it."""
    lane = tmp_path / "lane-b"
    shutil.copytree(CLONE_ROOT / "data" / "starter", lane, ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    for step in steps:
        shutil.copytree(_folder(step) / "rung", lane, dirs_exist_ok=True)
    return lane


def _run(lane: Path, *command: str) -> tuple[int, str]:
    # The test's own Python, with the app's packages, is `python` for the gate.
    env = {**os.environ, "PATH": f"{Path(sys.executable).parent}{os.pathsep}{os.environ['PATH']}"}
    done = subprocess.run(list(command), cwd=lane, env=env, capture_output=True, text=True, encoding="oem",
                          errors="replace", timeout=180, creationflags=NO_WINDOW, check=False)
    return done.returncode, done.stdout + done.stderr


@windows_only
def test_the_step_3_gate_passes_on_the_starter_and_fails_on_a_red_test(tmp_path: Path) -> None:
    lane = _lane_b(tmp_path, 3)

    code, shown = _run(lane, "cmd.exe", "/c", str(lane / "gate.bat"))
    assert (code, shown.strip().splitlines()[-1]) == (0, "GATE PASS"), shown

    (lane / "tests" / "test_red.py").write_text("def test_red() -> None:\n    assert False\n", encoding="utf-8")
    code, shown = _run(lane, "cmd.exe", "/c", str(lane / "gate.bat"))
    assert (code, shown.strip().splitlines()[-1]) == (1, "GATE FAIL"), shown


@windows_only
def test_the_step_5_gate_fails_until_the_ratchet_has_a_baseline(tmp_path: Path) -> None:
    lane = _lane_b(tmp_path, 3, 5)
    code, shown = _run(lane, "cmd.exe", "/c", str(lane / "gate.bat"))

    assert "RATCHET NOT CONFIRMED" in shown
    assert (code, shown.strip().splitlines()[-1]) == (1, "GATE FAIL"), shown


def _function(name: str, lines: int) -> str:
    return f"def {name}() -> int:\n" + "    x = 0\n" * (lines - 2) + "    return x\n"


@pytest.mark.windows_only
def test_the_ratchet_holds_new_and_recorded_sizes(tmp_path: Path) -> None:
    lane = _lane_b(tmp_path, 5)
    ratchet = (sys.executable, "ratchet.py")
    (lane / "app" / "big.py").write_text(_function("recorded", 60), encoding="utf-8")

    assert _run(lane, *ratchet)[0] == 3  # no baseline yet: not confirmed
    assert _run(lane, *ratchet, "--init")[0] == 0
    assert json.loads(_read(lane / "ratchet-baseline.json")) == {"app/big.py::recorded": 60}
    assert _run(lane, *ratchet, "--init")[0] == 1  # recorded once, never raised
    assert _run(lane, *ratchet)[0] == 0

    (lane / "app" / "big.py").write_text(_function("recorded", 61), encoding="utf-8")
    code, shown = _run(lane, *ratchet)
    assert code == 1 and "app/big.py::recorded: 61 lines (it was 60)" in shown

    (lane / "app" / "big.py").write_text(_function("recorded", 60) + _function("grown", 51), encoding="utf-8")
    code, shown = _run(lane, *ratchet)
    assert code == 1 and "app/big.py::grown: 51 lines (new" in shown

    (lane / "app" / "big.py").write_text("def broken(:\n", encoding="utf-8")
    assert _run(lane, *ratchet)[0] == 3
