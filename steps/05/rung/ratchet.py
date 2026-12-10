"""Size ratchet: a Python file stays within 400 lines and a function within 50.

    python ratchet.py --init   record what is already over the limits, once
    python ratchet.py          check: nothing new over a limit, nothing recorded grew

Exit 0 passes, 1 fails, and 3 means "not confirmed" (no baseline yet, or a file
that cannot be read or parsed), which fails the gate too. Split, never grow.
"""

import argparse
import ast
import json
import sys
from collections.abc import Iterator
from pathlib import Path

FILE_LIMIT = 400
FUNCTION_LIMIT = 50
ROOT = Path(__file__).resolve().parent
BASELINE = ROOT / "ratchet-baseline.json"
SKIP = {".git", ".venv", "venv", "__pycache__", ".pytest_cache", ".ruff_cache"}
PASS, FAIL, NOT_CONFIRMED = 0, 1, 3


class NotConfirmed(Exception):
    """Something the ratchet could not measure."""


def python_files() -> list[Path]:
    return sorted(p for p in ROOT.rglob("*.py") if not SKIP & set(p.relative_to(ROOT).parts))


def functions(tree: ast.AST, prefix: str = "") -> Iterator[tuple[str, int]]:
    """Every function with its dotted name, nested ones and methods included."""
    for node in ast.iter_child_nodes(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            name = f"{prefix}{node.name}"
            if not isinstance(node, ast.ClassDef):
                yield name, node.end_lineno - node.lineno + 1
            yield from functions(node, f"{name}.")


def oversized() -> dict[str, int]:
    """Each file or function over its limit, with its size in lines."""
    found = {}
    for path in python_files():
        shown = path.relative_to(ROOT).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
            tree = ast.parse(text, filename=shown)
        except (OSError, UnicodeDecodeError, SyntaxError) as error:
            raise NotConfirmed(f"cannot measure {shown}: {error}") from error
        if len(text.splitlines()) > FILE_LIMIT:
            found[shown] = len(text.splitlines())
        for name, lines in functions(tree):
            if lines > FUNCTION_LIMIT:
                found[f"{shown}::{name}"] = lines
    return found


def check() -> int:
    if not BASELINE.is_file():
        raise NotConfirmed(f"no {BASELINE.name} yet: run `python ratchet.py --init` once")
    try:
        allowed = json.loads(BASELINE.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise NotConfirmed(f"cannot read {BASELINE.name}: {error}") from error
    problems = [
        f"{item}: {lines} lines (new; the limit is {FUNCTION_LIMIT if '::' in item else FILE_LIMIT})"
        if item not in allowed else f"{item}: {lines} lines (it was {allowed[item]})"
        for item, lines in oversized().items()
        if lines > allowed.get(item, 0)
    ]
    for problem in problems:
        print(f"RATCHET FAIL {problem}. Split it, never grow it.")
    print("ratchet: pass" if not problems else f"ratchet: {len(problems)} over the limit")
    return FAIL if problems else PASS


def init() -> int:
    if BASELINE.exists():
        print(f"{BASELINE.name} already exists. The baseline is recorded once and never raised.")
        return FAIL
    found = oversized()
    BASELINE.write_text(json.dumps(found, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(f"ratchet: baseline recorded, {len(found)} item(s) already over the limits")
    return PASS


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--init", action="store_true", help="record the baseline, once")
    try:
        return init() if parser.parse_args().init else check()
    except NotConfirmed as error:
        print(f"RATCHET NOT CONFIRMED {error}")
        return NOT_CONFIRMED


if __name__ == "__main__":
    sys.exit(main())
