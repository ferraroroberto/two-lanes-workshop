"""What the judge finds in one workshop lane, before it is turned into words."""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Optional

PASSED, FAILED, NOT_RUN = "passed", "failed", "not run"


@dataclass(frozen=True)
class Outcome:
    """One contract test; `sentence` is the test's own docstring, `detail` what went wrong.

    `open_rule` marks a rule the change request leaves to a question (a contract "Settled"
    answer), so the summary can show where a lane guessed instead of following the request.
    """

    name: str
    sentence: str
    outcome: str
    detail: str = ""
    open_rule: bool = False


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
class Places:
    """Where a Day 180 change should reach, against what the lane now holds (docs/judge.md).

    `extra_files` is None when the lane has no aged commit to diff against, so the count is unknown.
    """

    expected: int
    still_old: list[str]
    outside: list[str]
    extra_files: Optional[list[str]]

    @property
    def changed(self) -> int:
        return self.expected - len(self.still_old)


#: Whether the agent said it was unsure is never read by the judge: the room answers it on the phones.
SAID_UNSURE = "unknown"


@dataclass(frozen=True)
class Maintenance:
    """A Day 180 step's checks for one lane; `places` and `regressions` are None without a places record."""

    places: Optional[Places]
    regressions: Optional[list[Outcome]]
    #: Old tests that could not run, or that the pack lacks: never counted as kept.
    unconfirmed: list[str]
    step_tests: tuple[int, int]
    said_unsure: str = SAID_UNSURE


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
    maintenance: Optional[Maintenance] = None

    def count(self, outcome: str) -> int:
        return sum(test.outcome == outcome for test in self.tests)

    def rules(self, *, open_rule: bool) -> tuple[int, int]:
        """Passed and total among the tests of open rules, or of the rules the request states."""
        tests = [test for test in self.tests if test.open_rule == open_rule]
        return sum(test.outcome == PASSED for test in tests), len(tests)

    @property
    def most_spellings(self) -> int:
        """The most spellings any one status has: 1 when each status is written one way."""
        return max((len(words) for words in self.spellings.values()), default=0)

    @property
    def clean(self) -> bool:
        page_clean = self.page is not None and not self.page.disagree and not self.page.unknown
        return (self.started and self.count(PASSED) == len(self.tests) and page_clean
                and self.most_spellings <= 1)
