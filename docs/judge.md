# The judge

`judge.bat N` scores both workshop lanes for step `N` (0 to 7, or `final`) the same way, and prints three things: the [score line](score-line.md), a plain-language summary and the numbers behind both. The code is `src/workshop/judge/`; the command is `python -m src.workshop judge N [--explain]`.

## What one run does

1. **The judge pack.** Step 0's contract tests ship in the clone (`src/workshop/judge/step0/`), so step 0 needs no password. From step 1 the judge opens the step's zip in `vault/`, `judge-01.zip` to `judge-07.zip` or `judge-final.zip`, through the vault module and asks for the slide's password once. Every run also includes step 0's tests, so a run is cumulative: step N tests steps 0 to N.
2. **Each lane, A then B.** The judge measures the code, starts the app once for the page check, then runs the pack's tests. Every test gets a **fresh copy of the app** on a free port, so one failure never spills into the next test. A few copies start ahead while a test runs. Every copy is stopped before the judge moves on.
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

The synonyms (`borrowed`, `loaned`, `checked_out`, `out` and their Spanish counterparts for `on_loan`; `broken` for `damaged`; `in_repair`, `maintenance` for `under_repair`, and more) live in `src/workshop/page.py`, which `bug.bat` shares.

## The summary

Every sentence is a template filled from the numbers, so every laptop says the same thing at no model cost. A failing test reads as behaviour, not as an assertion dump. Its sentence is the test's docstring, then the test's own assertion message:

> The waitlist after a return: the tool goes back to available instead of reserved.

When both lanes pass every test, the page agrees everywhere and no status has two spellings, the summary opens by saying that both lanes are clean.

From step 2 the summary then splits the tests in two: the rules the change request states, and the [open rules](../GLOSSARY.md), which it leaves to a question. A lane that follows the request but guesses what it leaves open shows the gap in the second count only:

> Rules the request states: A 22/22, B 22/22. Rules it leaves to a question: A 5/7, B 7/7.

The numbers repeat the split per lane, and mark each failing open-rule test `[open rule]`. The score line is unchanged.

## Writing judge pack tests

The judge packs are written in the git-ignored `facilitator/source/judge/` and [sealed into the vault](facilitator-guide.md#vault). Each pack is flat:

- **Files:** `step_NN_<topic>.py`, ordinary pytest, one file per step, with every earlier step's files included. Any folder inside the zip is ignored; only the file name is kept.
- **The fixture:** `api`, an `httpx.Client` bound to a fresh copy of the lane's app, freshly seeded. Tests take no other fixture, and no `conftest.py` is read.
- **A file is self-contained.** It imports nothing from the pack. A helper is a function in the same file.
- **The docstring names the behaviour** ("The waitlist after a return"). Each `assert` carries a message saying what the app did instead ("the tool goes back to {status} instead of reserved").
- **An open rule is marked.** A test that rests on one of the contract's "Settled" answers carries `@pytest.mark.open_rule`, which the judge registers. A test that also checks a stated rule is still marked, so the stated count never includes a guess.
- **Later rules hold.** A test of an earlier step must still pass under every later step's rules. `docs/api-contract.md` ends with the three rules this asks for.

The judge's own tests run a small fixture pack (`tests/fixtures/judge/pack/`) against two fixture lanes, clean and messy. They hold the score line and summary to a golden file (`tests/fixtures/judge/golden/`).

## Files it writes

Both live beside the lanes, never in the clone or in a lane.

- `results.jsonl`: one JSON record per run, holding the step, the score line, the summary, the prompt counts and every lane's figures. It is read by `judge final` and kept for the reveal and the dry run.
- `judge-N.md`, with `--explain`: the full results, and a prompt to paste into a third, read-only chat that explains them.

The clipboard copy uses Windows' `clip`. If it fails, the judge says so and carries on, and the line is on the screen to copy by hand.
