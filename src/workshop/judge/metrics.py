"""The shape of a lane's code and how it spells the statuses. Read only: the lane is never touched.

Counted: Python files and templates that git tracks or would track (new and not ignored),
minus tests, so a lane is not charged for proving its own work.
"""
from __future__ import annotations

import ast
import re
from pathlib import Path, PurePosixPath

from src.workshop.judge.model import Shape
from src.workshop.page import STATUSES, SYNONYMS
from src.workshop.shop import WorkshopError, run

TEMPLATE_SUFFIXES = (".html", ".htm", ".jinja", ".jinja2", ".j2")
LONG_FUNCTION = 50
#: A short quoted string in a template: where a status is compared or set.
_QUOTED = re.compile(r"""(["'])([^"'\n<>{}]{1,40})\1""")


def counted_files(lane: Path) -> list[str]:
    """The lane's app files, as git paths, in a stable order."""
    done = run(["git", "-C", str(lane), "ls-files", "-z", "--cached", "--others", "--exclude-standard"], timeout=60)
    if done.returncode != 0:
        raise WorkshopError(f"git could not list the files of {lane.name}: {done.stderr.strip()}")
    names = {name for name in done.stdout.split("\0") if name}
    return sorted(name for name in names if is_app_code(name) and (lane / name).is_file())


def is_app_code(name: str) -> bool:
    """A git path the shape counts: Python or a template, and not a test."""
    path = PurePosixPath(name)
    if path.suffix not in (".py", *TEMPLATE_SUFFIXES):
        return False
    in_tests = any(part in ("tests", "test") for part in path.parts[:-1])
    test_file = path.name.startswith("test_") or path.name.endswith("_test.py") or path.name == "conftest.py"
    return not (in_tests or test_file)


def spelling_of(text: str) -> str:
    """A literal as a status would be written in the API: case, spaces and hyphens set aside."""
    return re.sub(r"[\s-]+", "_", text.strip().lower())


def status_of(spelling: str) -> str:
    """The contract status a spelling stands for, or '' when it is not a status."""
    return spelling if spelling in STATUSES else SYNONYMS.get(spelling, "")


def _literals(name: str, text: str) -> list[str]:
    if name.endswith(".py"):
        tree = ast.parse(text)
        return [node.value for node in ast.walk(tree) if isinstance(node, ast.Constant) and isinstance(node.value, str)]
    return [match[2] for match in _QUOTED.finditer(text)]


def _long_functions(name: str, tree: ast.AST) -> list[str]:
    found = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.end_lineno:
            length = node.end_lineno - node.lineno + 1
            if length > LONG_FUNCTION:
                found.append(f"{name}:{node.name} ({length} lines)")
    return found


def measure(lane: Path) -> tuple[Shape, dict[str, list[str]]]:
    """The lane's shape, and each status found in its code with its spellings."""
    sizes: dict[str, int] = {}
    long_functions: list[str] = []
    unparsed: list[str] = []
    spellings: dict[str, set[str]] = {}
    for name in counted_files(lane):
        text = (lane / name).read_text(encoding="utf-8", errors="replace")
        sizes[name] = len(text.splitlines())
        try:
            literals = _literals(name, text)
            if name.endswith(".py"):
                long_functions += _long_functions(name, ast.parse(text))
        except (SyntaxError, ValueError):
            unparsed.append(name)
            continue
        for literal in literals:
            spelling = spelling_of(literal)
            if status := status_of(spelling):
                spellings.setdefault(status, set()).add(spelling)
    largest = max(sizes.items(), key=lambda item: (item[1], item[0]), default=None)
    shape = Shape(loc=sum(sizes.values()), files=len(sizes), largest=largest,
                  long_functions=long_functions, unparsed=unparsed)
    ordered = {status: sorted(spellings[status], key=lambda word: (word != status, word))
               for status in STATUSES if status in spellings}
    return shape, ordered
