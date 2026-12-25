"""Every tracked text file describes a general community workshop, never where or for whom it is run."""
from __future__ import annotations

import re
import tomllib
from pathlib import Path

from src.workshop.shop import CLONE_ROOT, run

#: Words that tie the workshop to a workplace, in both languages; the replacements are in CLAUDE.md.
WORKPLACE = re.compile(
    r"\b(compan(y|ies)|corporat\w*|corporativ\w*|employ(er|ee)s?|colleagues?|co-?workers?|workplace"
    r"|organi[sz]ations?|organizaci[oó]n|empresas?|compa[nñ]er[oa]s?|inform[aá]tica|training cent(re|er)"
    r"|centro de formaci[oó]n|work (laptop|repo)s?|repositorios? de trabajo|(?<!referrer-)polic(y|ies)|pol[ií]tica"
    r"|internal (documentation|package|index|url)s?|documentaci[oó]n interna|[ií]ndice interno)\b",
    re.IGNORECASE,
)
#: "IT" as the department, which only the capitals tell apart from the pronoun.
DEPARTMENT = re.compile(r"\bIT\b")


def _tracked_text_files() -> list[Path]:
    done = run(["git", "-C", str(CLONE_ROOT), "ls-files", "-z"], timeout=60)
    assert done.returncode == 0, done.stderr
    fleet = tomllib.loads((CLONE_ROOT / ".fleet.toml").read_text(encoding="utf-8"))
    vendored = {entry["dest"] for entry in fleet.get("vendored", {}).values()}
    names = [name for name in done.stdout.split("\0") if name and name not in vendored]
    return [CLONE_ROOT / name for name in names if not name.endswith(".zip") and name != "tests/unit/repo/test_public_text.py"]


def test_no_tracked_file_names_a_workplace() -> None:
    hits = []
    for path in _tracked_text_files():
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        for number, line in enumerate(text.splitlines(), 1):
            found = WORKPLACE.search(line) or DEPARTMENT.search(line)
            if found:
                hits.append(f"{path.relative_to(CLONE_ROOT).as_posix()}:{number}: {found.group(0)}")
    assert not hits, "workplace wording in tracked files:\n" + "\n".join(hits)
