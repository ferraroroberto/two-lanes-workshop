"""What the judge finds in one workshop lane, before it is turned into words."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

PASSED, FAILED, NOT_RUN = "passed", "failed", "not run"


@dataclass(frozen=True)
class Outcome:
    """One contract test; `sentence` is the test's own docstring, `detail` what went wrong."""

    name: str
    sentence: str
    outcome: str
    detail: str = ""


@dataclass(frozen=True)
class PageCheck:
    """Tools whose page row disagrees with the API, and tools the judge could not read on the page."""

    checked: int
    disagree: list[str] = field(default_factory=list)
    unknown: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class Shape:
    """The app code's size: tracked or new files, minus tests and anything git ignores."""

    loc: int
    files: int
    largest: Optional[tuple[str, int]]
    long_functions: list[str] = field(default_factory=list)
    unparsed: list[str] = field(default_factory=list)


@dataclass(frozen=True)
class LaneScore:
    name: str
    started: bool
    start_error: str
    tests: list[Outcome]
    page: Optional[PageCheck]
    shape: Shape
    #: Each contract status found in the code, with every spelling it is written in.
    spellings: dict[str, list[str]]

    def count(self, outcome: str) -> int:
        return sum(test.outcome == outcome for test in self.tests)

    @property
    def most_spellings(self) -> int:
        """The most spellings any one status has: 1 when each status is written one way."""
        return max((len(words) for words in self.spellings.values()), default=0)

    @property
    def clean(self) -> bool:
        page_clean = self.page is not None and not self.page.disagree and not self.page.unknown
        return (self.started and self.count(PASSED) == len(self.tests) and page_clean
                and self.most_spellings <= 1)
