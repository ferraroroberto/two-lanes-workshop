# The judge

`scripts\judge.bat N` scores both workshop lanes for step `N` (0 to 7, or `final`) the same way, and prints three things: the [score line](score-line.md), a plain-language summary and the numbers behind both. The code is `src/workshop/judge/`; the command is `python -m src.workshop judge N [--explain]`.

## What one run does

1. **The judge pack.** Step 0's contract tests ship in the clone (`src/workshop/judge/step0/`), so step 0 needs no password. From step 1 the judge opens the step's zip in `data/vault/`, `judge-01.zip` to `judge-07.zip` or `judge-final.zip`, through the vault module and asks for the slide's password once. Every run also includes step 0's tests, so a run is cumulative: step N tests steps 0 to N.
2. **Each lane, A then B.** The judge measures the code, starts the app once for the page check, then runs the pack's tests. Every test gets a **fresh copy of the app** on a free port, so one failure never spills into the next test. A few copies start ahead while a test runs. Every copy is stopped before the judge moves on. Each copy is reached over one keep-alive connection that the start-up poll, the page check and the test share, and the judge closes it with a reset, so a full pass leaves almost no sockets in TIME_WAIT on the machine.
3. **The output.** It prints the score line, the summary and the numbers. It copies the score line for steps 1 to 7, asks how many prompts each lane took, and appends the run to `results.jsonl`.

The judge never changes a lane. It reads files, runs the app with `PYTHONDONTWRITEBYTECODE`, and talks to it over HTTP. Nothing is installed into a lane.

## What it measures

| Measure | How |
|---|---|
| **Contract tests** | Passed out of total. An app that never starts scores 0, and its tests are `not run`. A test whose own fresh app fails to start is `not run`. A `not run` test is never a pass. |
| **Page against API** | A short tour first borrows, reserves, returns, damages and starts a repair, as far as the step's contract goes, so the page has more to show than a row of `available`. Then, for each tool, the status word in the page row holding its name is compared with `GET /api/tools/{id}`. Synonyms count as the status they mean. A tool whose row or status word cannot be found is `unknown`, never a match. A heuristic, and labelled as one. |
| **Shape** | Lines, files, the largest file and functions over 50 lines. Counted over `.py` files and templates (`.html`, `.jinja`, `.j2`) that git tracks, or would track because they are new and not ignored. Test files (`tests/`, `test_*.py`, `conftest.py`) are left out, so a lane is not charged for proving its own work. |
| **Status spellings** | Every string literal in the code, and every quoted string in a template, that names a status. A literal is compared after case, spaces and hyphens are set aside, so `On loan` and `on_loan` are one spelling and `borrowed` is another. The score line gives **the most spellings any one status has**: `1 status` when each status is written one way. |
| **Cost** | Prompts sent, as the participant reports them after each step. `judge final` adds them up; a step with no answer is `not confirmed`. |

The statuses counted are Day 1's five, plus `retired`, which the aged apps' backlog adds, and `lost`, which Day 180 adds. The synonyms (`borrowed`, `loaned`, `checked_out`, `out` and their Spanish counterparts for `on_loan`; `broken` for `damaged`; `in_repair`, `maintenance` for `under_repair`, and more) live in `src/workshop/page.py`, which `scripts\bug.bat` shares.

## The summary

Every sentence is a template filled from the numbers, so every laptop says the same thing at no model cost. A failing test reads as behaviour, not as an assertion dump. Its sentence is the test's docstring, then the test's own assertion message:

> The waitlist after a return: the tool goes back to available instead of reserved.

When both lanes pass every test, the page agrees everywhere and no status has two spellings, the summary opens by saying that both lanes are clean.

From step 2 the summary then splits the tests in two: the rules the change request states, and the [open rules](../GLOSSARY.md), which it leaves to a question. A lane that follows the request but guesses what it leaves open shows the gap in the second count only:

> Rules the request states: A 22/22, B 22/22. Rules it leaves to a question: A 5/7, B 7/7.

The numbers repeat the split per lane, and mark each failing open-rule test `[open rule]`. The score line is unchanged.

## Day 180 maintenance checks

From step 4 the judge works in the Day 180 round, on the aged apps, and adds maintenance checks per lane to the summary and the numbers. The score line keeps its shape, so the board's parser is unchanged.

| Check | How |
|---|---|
| **The step's own checks** | The tests of the step's own file, `step_NN_*.py`, passed out of total. |
| **Places** | The places record lists every place the step's concept lives in each aged lane, such as every literal and branch of the loan period. A place still holds the old rule while its pattern is still found in its file. The judge reports places changed out of places expected, and names the ones that still hold the old rule. |
| **The old rule elsewhere** | The same patterns found in other app files, or more often than recorded in a place's file: a copy beside the one that should have changed, or a concept moved under a new name. A heuristic, and labelled as one. |
| **Extra files** | App files changed, added or removed since the commit tagged `day-180`, beyond the places' files. Tests and documents are not counted, as in the shape. A lane without the tag gets `unknown`. |
| **Regressions** | The tests of the hidden suite that passed when the lane was frozen and fail now, each named by its sentence. A test the step's own rule replaces is left out. An old test that could not run, or that the pack lacks, is `not confirmed`, never kept. |
| **Said unsure** | Whether the agent said it was unsure, or asked, before changing a rule that conflicts with an earlier decision. A script cannot read it from the editor, so the judge prints `unknown` and the room answers it on the phones, as self-reported. |

Without a places record in the pack, places and regressions are `not confirmed`, and the summary says so.

**Tests out of force.** A hidden-suite test that the backlog retired, or that the step's own rule replaces, asserts a rule no longer in force. The judge leaves both out of the score, the score line included, so a lane that made the change correctly is not scored down for it. The places record lists them: `retired` and `replaced`.


The judge packs are written in the git-ignored `facilitator/source/judge/` and [sealed into the vault](facilitator-guide.md#vault). Each pack is flat:

- **Files:** `step_NN_<topic>.py`, ordinary pytest, one file per step. A Day 1 pack includes every earlier step's files. Any folder inside the zip is ignored; only the file name is kept.
- **The fixture:** `api`, the `httpx.Client` of a fresh copy of the lane's app, freshly seeded and already connected. Tests take no other fixture, and no `conftest.py` is read.
- **A file is self-contained.** It imports nothing from the pack. A helper is a function in the same file.
- **The docstring names the behaviour** ("The waitlist after a return"). Each `assert` carries a message saying what the app did instead ("the tool goes back to {status} instead of reserved").
- **An open rule is marked.** A test that rests on one of the contract's "Settled" answers carries `@pytest.mark.open_rule`, which the judge registers. A test that also checks a stated rule is still marked, so the stated count never includes a guess.
- **Later rules hold.** A Day 1 test must still pass on the aged apps, under the backlog's rules. `docs/api-contract.md` ends with the rules this asks for.

**A Day 180 pack** holds the step's own file, not the Day 180 steps before it, since each starts from the aged app. It also holds the hidden suite (Day 1's files and `backlog_NN_<topic>.py`, as in [the aging factory](aging.md#the-hidden-suite)) and `places.json`. The vault build writes that record from the source's `day180/places-NN.json`, adding each lane's `passing` from the freeze (`day180/freeze.json`, written by `python -m scripts.freeze_day180 --run <run>`) and `retired` from the backlog's `RETIRES` tables:

```json
{
  "replaced": ["backlog_15_overdue.py::test_overdue_report"],
  "lanes": {
    "a": {
      "places": [{"what": "the due date", "file": "app/main.py", "old": "a regular expression for the old rule there"}],
      "passing": ["backlog_09_limits.py::test_limit_per_tier"]
    },
    "b": {"places": [], "passing": []}
  }
}
```

- `places`: each place's name as the summary says it, its file in the lane, and a pattern that matches the old rule in that place only. Two places with one pattern in one file are counted together, so the judge can say how many still hold the old rule but not which.
- `passing`: the hidden-suite tests, as `file::test`, that passed in the lane at the freeze.
- `replaced`: the tests the step's own rule replaces, out of the score and never counted as regressions.
- `retired`: the tests the backlog took out of force before the freeze, out of the score.

The judge's own tests run a small fixture pack (`tests/fixtures/judge/pack/`) against two fixture lanes, clean and messy. They hold the score line and summary to a golden file (`tests/fixtures/judge/golden/`). The Day 180 checks have their own fixture, an aged lane and a pack with a places record (`tests/fixtures/judge/aged/`, `tests/fixtures/judge/day180/`): one lane changes half the places and breaks one old behaviour, and every number is checked.

## Files it writes

Both live beside the lanes, never in the clone or in a lane.

- `results.jsonl`: one JSON record per run, holding the step, the score line, the summary, the prompt counts and every lane's figures. It is read by `judge final` and kept for the reveal and the dry run.
- `judge-N.md`, with `--explain`: the full results, and a prompt to paste into a third, read-only chat that explains them.

The clipboard copy uses Windows' `clip`. If it fails, the judge says so and carries on, and the line is on the screen to copy by hand.
