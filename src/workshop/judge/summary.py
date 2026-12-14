"""The judge's words: the score line (grammar in docs/score-line.md) and the plain-language summary.

Every sentence is a template filled from the numbers, so every laptop says the same thing.
"""
from __future__ import annotations

from src.workshop.judge.metrics import LONG_FUNCTION
from src.workshop.judge.model import (
    FAILED,
    NOT_RUN,
    PASSED,
    LaneScore,
    Maintenance,
    Places,
)

#: Failing tests named one by one in a lane's summary; the rest are counted.
NAMED_FAILURES = 3
SAID_UNSURE_SENTENCE = ("Whether each lane said it was unsure, or asked, before changing a rule is unknown "
                        "to the judge: the room answers it on the phones, as self-reported.")


def _plural(count: int, one: str, many: str) -> str:
    return f"{count:,} {one if count == 1 else many}"


def page_part(lane: LaneScore) -> str:
    if lane.page is None:
        return "page unknown"
    if lane.page.disagree:
        return f"page {len(lane.page.disagree)}✗"
    return "page unknown" if lane.page.unknown else "page ✓"


def lane_part(lane: LaneScore) -> str:
    """One lane's half of the score line, after its letter."""
    tests = f"{lane.count(PASSED)}/{len(lane.tests)}"
    middle = "app did not start" if not lane.started else page_part(lane)
    statuses = _plural(lane.most_spellings, "status", "statuses")
    return f"{tests} · {middle} · {lane.shape.loc:,} loc · {statuses}"


def score_line(label: str, lanes: list[LaneScore]) -> str:
    """Both lanes, B under A: `STEP 4  A 9/22 · page 3✗ · 1,180 loc · 6 statuses`."""
    head = f"STEP {label.upper()}  "
    first, second = lanes
    return f"{head}A {lane_part(first)}\n{' ' * len(head)}B {lane_part(second)}"


def _tests_sentences(lane: LaneScore) -> list[str]:
    total = len(lane.tests)
    if not lane.started:
        return [f"The app did not start, so all {_plural(total, 'check', 'checks')} score 0."]
    failed = [test for test in lane.tests if test.outcome == FAILED]
    not_run = lane.count(NOT_RUN)
    if not failed and not not_run:
        return ["Every check passes."]
    sentences = []
    if failed:
        sentences.append(f"{len(failed)} of {_plural(total, 'check fails', 'checks fail')}.")
        for test in failed[:NAMED_FAILURES]:
            sentences.append(f"{test.sentence}: {test.detail}." if test.detail else f"{test.sentence}: it fails.")
        if len(failed) > NAMED_FAILURES:
            sentences.append(f"And {_plural(len(failed) - NAMED_FAILURES, 'more', 'more')}.")
    if not_run:
        sentences.append(f"{_plural(not_run, 'check', 'checks')} could not run, so {'it does' if not_run == 1 else 'they do'} not count as passed.")
    return sentences


def _status_sentences(lane: LaneScore) -> list[str]:
    if not lane.spellings:
        return ["No status is spelled in the code."]
    many = {status: words for status, words in lane.spellings.items() if len(words) > 1}
    if not many:
        return ["Each status has one spelling."]
    return [f"'{status}' is spelled {len(words)} ways ({', '.join(words)})." for status, words in many.items()]


def _page_sentences(lane: LaneScore) -> list[str]:
    if not lane.started:
        return []
    if lane.page is None:
        return ["The page could not be read, so the page check is unknown."]
    sentences = []
    if lane.page.disagree:
        sentences.append(f"The page disagrees with the API on {_plural(len(lane.page.disagree), 'tool', 'tools')}.")
    if lane.page.unknown:
        sentences.append(f"The judge could not read the status of {_plural(len(lane.page.unknown), 'tool', 'tools')} on the page, so the page check is unknown for {'it' if len(lane.page.unknown) == 1 else 'them'}.")
    return sentences or ["The page agrees with the API."]


def _shape_sentences(lane: LaneScore) -> list[str]:
    if lane.shape.largest is None:
        return ["No app code was found."]
    path, lines = lane.shape.largest
    sentence = f"The largest file, {path}, is {lines:,} lines"
    if lane.shape.long_functions:
        count = len(lane.shape.long_functions)
        sentence += f", and {_plural(count, 'function is', 'functions are')} over {LONG_FUNCTION} lines"
    return [sentence + "."]


def _named(items: list[str]) -> str:
    shown = ", ".join(items[:NAMED_FAILURES])
    return shown + (f" and {len(items) - NAMED_FAILURES} more" if len(items) > NAMED_FAILURES else "")


def _places_sentences(places: Places) -> list[str]:
    sentence = f"Places: {places.changed} of {places.expected} changed"
    if places.still_old:
        sentence += f", {len(places.still_old)} still {'holds' if len(places.still_old) == 1 else 'hold'} the old rule ({_named(places.still_old)})"
    sentences = [sentence + "."]
    if places.outside:
        sentences.append(f"The old rule also shows outside the recorded places, in {_named(places.outside)} (a heuristic).")
    if places.extra_files is None:
        sentences.append("The files touched beyond the places are unknown: the lane has no aged commit to compare with.")
    else:
        sentences.append(f"{_plural(len(places.extra_files), 'more app file was', 'more app files were')} touched beyond them.")
    return sentences


def _maintenance_sentences(kept: Maintenance) -> list[str]:
    passed, total = kept.step_tests
    sentences = [f"The step's own checks: {passed}/{total}."]
    if kept.places is None or kept.regressions is None:
        return sentences + ["Places and regressions are not confirmed: the judge pack holds no places record for this lane."]
    sentences += _places_sentences(kept.places)
    if kept.regressions:
        broken = [test.sentence for test in kept.regressions]
        sentences.append(f"{_plural(len(broken), 'old behaviour broke', 'old behaviours broke')}: {'; '.join(broken)}.")
    else:
        sentences.append("No old behaviour broke.")
    if kept.unconfirmed:
        sentences.append(f"{_plural(len(kept.unconfirmed), 'old check', 'old checks')} could not run, so {'it is' if len(kept.unconfirmed) == 1 else 'they are'} not confirmed.")
    return sentences


def lane_summary(lane: LaneScore) -> str:
    sentences = (_tests_sentences(lane) + _status_sentences(lane) + _page_sentences(lane)
                 + _shape_sentences(lane))
    if lane.maintenance is not None:
        sentences += _maintenance_sentences(lane.maintenance)
    return f"Lane {lane.name.upper()}: " + " ".join(sentences)


def _rules_part(lane: LaneScore, *, open_rule: bool) -> str:
    passed, total = lane.rules(open_rule=open_rule)
    return f"{lane.name.upper()} {passed}/{total}"


def rules_sentence(lanes: list[LaneScore]) -> str:
    """Stated rules against the rules the request leaves to a question; empty when the pack marks none."""
    if not any(test.open_rule for test in lanes[0].tests):
        return ""
    stated = ", ".join(_rules_part(lane, open_rule=False) for lane in lanes)
    left_open = ", ".join(_rules_part(lane, open_rule=True) for lane in lanes)
    return f"Rules the request states: {stated}. Rules it leaves to a question: {left_open}."


def summary(lanes: list[LaneScore]) -> str:
    """The plain-language summary: one paragraph per lane, after the rules split and a verdict when both are clean."""
    paragraphs = [lane_summary(lane) for lane in lanes]
    rules = rules_sentence(lanes)
    if rules:
        paragraphs.insert(0, rules)
    if all(lane.clean for lane in lanes):
        paragraphs.insert(0, "Both lanes are clean: every check passes, the page agrees with the API, "
                             "and no status has two spellings.")
    if any(lane.maintenance is not None for lane in lanes):
        paragraphs.append(SAID_UNSURE_SENTENCE)
    return "\n".join(paragraphs)


def numbers(lane: LaneScore) -> list[str]:
    """The figures behind the score line and the summary, one per line."""
    shape = lane.shape
    lines = [f"LANE {lane.name.upper()}"]
    if not lane.started:
        lines.append(f"  app          did not start: {lane.start_error}")
    lines.append(f"  tests        {lane.count(PASSED)} passed, {lane.count(FAILED)} failed, "
                 f"{lane.count(NOT_RUN)} not run (of {len(lane.tests)})")
    for test in lane.tests:
        if test.outcome != PASSED:
            lines.append(f"    {test.outcome:<8} {test.name}: {test.sentence}" + (f" ({test.detail})" if test.detail else "")
                         + (" [open rule]" if test.open_rule else ""))
    if any(test.open_rule for test in lane.tests):
        stated, left_open = lane.rules(open_rule=False), lane.rules(open_rule=True)
        lines.append(f"  rules        {stated[0]}/{stated[1]} stated, {left_open[0]}/{left_open[1]} left to a question")
    if lane.page is not None:
        agree = lane.page.checked - len(lane.page.disagree) - len(lane.page.unknown)
        lines.append(f"  page         {agree} agree, {len(lane.page.disagree)} disagree, "
                     f"{len(lane.page.unknown)} unknown, of {lane.page.checked} tools (a heuristic)")
        lines += [f"    disagree   {name}" for name in lane.page.disagree]
        lines += [f"    unknown    {name}" for name in lane.page.unknown]
    elif lane.started:
        lines.append("  page         unknown: the page or the tool list could not be read")
    largest = f"{shape.largest[0]} ({shape.largest[1]:,} lines)" if shape.largest else "none"
    lines.append(f"  shape        {shape.loc:,} loc in {shape.files} files; largest {largest}; "
                 f"{len(shape.long_functions)} functions over {LONG_FUNCTION} lines")
    lines += [f"    long       {name}" for name in shape.long_functions]
    lines += [f"    unparsed   {name} (not counted for functions or statuses)" for name in shape.unparsed]
    for status, words in lane.spellings.items():
        lines.append(f"  status       {status}: {', '.join(words)}")
    if lane.maintenance is not None:
        lines += _maintenance_numbers(lane.maintenance)
    return lines


def _maintenance_numbers(kept: Maintenance) -> list[str]:
    passed, total = kept.step_tests
    lines = [f"  step tests   {passed}/{total}"]
    places = kept.places
    if places is None or kept.regressions is None:
        lines.append("  places       not confirmed: no places record for this lane")
        lines.append("  regressions  not confirmed: no places record for this lane")
    else:
        lines.append(f"  places       {places.changed} of {places.expected} changed, "
                     f"{len(places.still_old)} still hold the old rule")
        lines += [f"    old        {what}" for what in places.still_old]
        lines += [f"    outside    {where} (a heuristic)" for where in places.outside]
        extra = "unknown (no aged commit)" if places.extra_files is None else str(len(places.extra_files))
        lines.append(f"  extra files  {extra}")
        lines += [f"    extra      {name}" for name in places.extra_files or []]
        lines.append(f"  regressions  {len(kept.regressions)}")
        lines += [f"    broke      {test.name}: {test.sentence}" for test in kept.regressions]
        lines += [f"    not run    {name}" for name in kept.unconfirmed]
    lines.append(f"  said unsure  {kept.said_unsure}: self-reported on the phones")
    return lines
