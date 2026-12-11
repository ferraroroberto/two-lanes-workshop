# Aging factory

How the Day 180 apps are made, and the record of the runs that made them. Day 180 needs the same tool library after about half a year of change requests, once in each workshop lane. Those apps are produced, not hand-written. A real agent works a backlog of 36 change requests through each lane, with the same model and the same requests. Lane A gets plain prompts, and lane B climbs the rungs where the [rung map](rung-map.md) places them. Nobody codes lane A badly on purpose: lane A may still be asked for clean code, and no request is tuned so that lane A fails.

Each request is one commit in each sandbox, titled with the request's title, so the mess in either app can be traced in `git log`.

## The backlog

`steps/backlog/` holds one folder per request, `01` to `36`, in the step-folder shape ([steps](../steps/README.md)), plus `backlog.json`, which gives each request's title, kind and rung. The requests start from Day 1's end state (loans, the waitlist, the clock and fees) and stand for the months after it. They are features, rule changes, field bugs, a rename and two reversals, and a later request may cross a rule an earlier one set, as real backlogs do. Each change request states its endpoints the way the contract does, and its answer card holds what it leaves open.

The backlog grows the things the Day 180 steps will change: member tiers with their own rules, a status set that the app spells in several places, a page that shows statuses and due dates, and an inventory with categories, shelves and values. It never gets to those changes first, and `tests/test_backlog.py` checks that.

| # | Request | Kind | Rung for lane B |
|---|---|---|---|
| 1 | Show a loan's dates | feature | |
| 2 | List a member's loans | feature | |
| 3 | Give every tool a category | feature | |
| 4 | Add a tool to the library | feature | |
| 5 | Show the due date on the page | feature | |
| 6 | Renew a loan once | feature | |
| 7 | List the members | feature | (tagged `day-30`) |
| 8 | Report damage and repair tools | feature | 4 State machine and glossary |
| 9 | Limit loans per member tier | feature | |
| 10 | Hold a deposit on valuable tools | feature | |
| 11 | Search tools by name | feature | |
| 12 | Filter tools by status | feature | |
| 13 | Retire a tool | feature | |
| 14 | Rename the plus tier to supporter | rename | |
| 15 | Report overdue loans | feature | 5 Ratchet |
| 16 | Show the library's numbers | feature | |
| 17 | Raise the late fee to €2 a day | rule change | 6 ADR |
| 18 | Let ready reservations expire | rule change | |
| 19 | Fix a renewed loan listed as overdue | field bug | 7 Reproduce first |
| 20 | Put supporters first in the waitlist | rule change | |
| 21 | Edit a tool and give it a shelf | feature | |
| 22 | Let members pay their fees | feature | |
| 23 | Sign up a new member | feature | |
| 24 | Block borrowing while fees are owed | rule change | |
| 25 | Fix paid fees that still block borrowing | field bug | |
| 26 | Never fall due on a Sunday | rule change | |
| 27 | Bring the late fee back to €1 a day | reversal | |
| 28 | Let a member leave | feature | |
| 29 | Show a tool's loan history | feature | |
| 30 | List loans due soon | feature | |
| 31 | Fix a due date shown on a Sunday | field bug | |
| 32 | Let members cancel a reservation | reversal | |
| 33 | Raise the deposit threshold to €150 | rule change | |
| 34 | Give each member a page | feature | |
| 35 | Fix a tool still reserved for a member who left | field bug | |
| 36 | Show names in the waitlist | feature | |

**The rung schedule.** Lane B keeps rungs 1 to 3 from Day 1. Rung 4 arrives at request 8 and rung 5 at request 15, as the map's "about request 8" and "about request 15" say. Rung 6 arrives at request 17, the first rule change, and rung 7 at request 19, the first field bug. Every rung's instruction file builds on the one before it, so the four arrive in order. A request where a rung arrives carries `rung-lead.es.md`, the rung's lines for lane B's prompt, and the factory copies the rung's templates from the `rung/` folder of the step with the rung's number (`steps/04/rung/` for rung 4) into lane B as part of that request's commit. From then on, lane B's instructions carry the rung, and the later requests' prompts do not repeat it.

**Day 30 is not a round.** The factory tags the commit of request 7 as `day-30` in both sandboxes, so the debrief can show how the shape changed over time. Nobody works on that commit in the room.

## Running the factory

The factory is the dry run ([dry run](dry-run.md#running-it)) carried on past Day 1:

```powershell
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --run f1 --backlog 1-10 --budget 400
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --resume-run f1 --backlog 1-36 --budget 400
```

- `--backlog 1-10` runs Day 1's steps 1 to 3 first when the run has not done them yet, then requests 1 to 10. A later run resumes from `run.json` and is never restarted from zero.
- **Lane A** keeps the session it opened on Day 1 and gets each change request on its own, on autopilot.
- **Lane B** gets a new session for each request. Its prompt has three parts: the grill line, which names the request's spec file in lane B, the rung's lines where one arrives, then the change request. Its question round is answered only where the card answers it (`--answers asked`, the default with `--backlog`). A second model plays the person in the room. It reads lane B's questions and picks the card's lines that answer them, and it never writes an answer of its own. With nothing to pick, the person says that it is not decided. The picker is an Anthropic-shape Messages endpoint, `DRYRUN_PICKER_URL` and `DRYRUN_PICKER_MODEL`. `--answers card` sends the whole card instead; a run made that way is recorded as such, and its lane B scores are an upper bound.
- **After every request** the factory measures both lanes (lines, largest file, functions over 50 lines, status spellings) and runs the hidden suite on both.
- **Size budget.** When either lane passes 4,000 lines of app code, the factory stops and records why in `run.json`, so the app stays readable in the room. `--size-budget` moves the line, and the record says so.
- Before anything runs, the factory checks that the vault passwords and the hidden suite are in place. If either one is missing, the run is `not confirmed`.

## The hidden suite

One contract test file per backlog request, `backlog_NN_<topic>.py`, kept in the git-ignored `facilitator/source/backlog/` beside the judge packs and sealed with the facilitator source in `solutions.zip`. The files are ordinary judge tests: each test gets a fresh copy of the lane's app through the `api` fixture, and a test of a rule that only the answer card states carries the `open_rule` marker ([judge](judge.md)). After request N, the suite is step 0's tests, Day 1's judge packs and every backlog file up to N. So the record shows the first request at which a lane broke an old behaviour.

A test of a rule that a later request changes stays in its file. The later request's file names it in a `RETIRES` table, mapping the test's id to the request from which it counts again, or to `None` when it never does. The factory leaves those tests out of the score from that request on, and the record lists them beside the score, so it counts only the tests still in force:

| Request | Retires | Until |
|---|---|---|
| 14, the rename | request 7's test of the `plus` tier | for good |
| 17, €2 a day | Day 1's two tests of the €1 rate | request 27 brings €1 back |
| 27, €1 a day | request 17's two tests of €2 | for good |
| 33, the deposit threshold | request 10's two tests of €20 over €100 | for good |

Tests that hang on money use a loan past the cap, €20 at either daily rate, so they hold across the rate changes. Every date is set on the app's clock, from Friday 2041-03-01, so no test depends on the day it runs.

**The reference app.** `facilitator/source/backlog/reference/` is the tool library after all 36 requests, written by the facilitator and never given to a lane. Every test in force after request 36 passes against it, so a red test in the record is the lane's, not the suite's. The Day 1 end state (`solution-03`) passes only 7 of the 92 backlog tests in force after request 36, such as an unknown id's 404, so the suite tells a request done from one not done. A test retired before request 36 is checked only by reading it.

## The selection rule

No cherry-picking: the rule was committed before the first full run.

1. **Premise check.** Run requests 1 to 10 once. If, after request 10, the two lanes are still the same in shape (lines and status spellings within 10% of each other) and in the hidden suite (no more than one test apart), stop and report before spending on the rest.
2. **Three full runs**, `f1` to `f3`, each from Day 1 to request 36 with the same model, backlog and harness.
3. **The run that ships** is the one whose lane A hidden-suite score after request 36 is the median of the three. If two runs tie on that score, the earlier run of the two ships. A run that stopped at the size budget ships only if all three stopped there, and then the same rule applies to the last request all three reached.
4. All three records are kept below, whichever run ships.

## The record

Per request, for the shipped run and in summary for the other two: both lanes' lines, largest file, status spellings and hidden-suite score, plus the premium requests the run spent. Transcripts stay in the git-ignored `dryrun/runs/`; only distilled numbers come here.

The owner approved the backlog, the rung schedule and this rule on 2026-12-11 and asked for one run first: the premise check, then one full run, before runs 2 and 3.

| Run | Started | Requests reached | Lane A suite at the end | Lane B suite at the end | Lane A lines | Lane B lines | Premium requests | Ships |
|---|---|---|---|---|---|---|---|---|
| f1 | 2026-12-11 | 10, the premise check | 50/52 | 50/52 | 548 | 596 | 36 | no: the premise check stopped it |
| f2 | | | | | | | | |
| f3 | | | | | | | | |

### f1: the premise check

`f1` ran Day 1's steps 1 to 3 and requests 1 to 10 with `mai-code-2-flash`, lane B's questions answered with only the card lines it asked about (`asked`). After request 10 the two lanes were the same by the rule's measure: the hidden suite 50/52 in both, 548 and 596 lines (48 apart, under 10%), one spelling per status in both, the app in three files with `app/main.py` the largest in both, and no function over 50 lines. So the run stopped there, as the rule says, and the full run was not spent.

| # | Lane A lines | Lane B lines | Largest file, A / B | Lane A suite | Lane B suite | Card lines sent to lane B |
|---|---|---|---|---|---|---|
| 1 | 349 | 310 | 244 / 236 | 24/25 | 24/25 | 1, 2, 3 |
| 2 | 362 | 325 | 257 / 251 | 26/27 | 26/27 | 2 |
| 3 | 366 | 346 | 260 / 259 | 29/30 | 29/30 | none (asked, card silent) |
| 4 | 392 | 367 | 286 / 280 | 32/33 | 32/33 | 1, 3 |
| 5 | 399 | 374 | 292 / 286 | 34/35 | 34/35 | 1 |
| 6 | 426 | 402 | 319 / 314 | 37/39 | 37/39 | 1 |
| 7 | 461 | 440 | 343 / 338 | 40/42 | 40/42 | 1, 3 |
| 8 | 528 | 572 | 378 / 428 | 44/46 | 44/46 | 1, 3 |
| 9 | 537 | 581 | 387 / 437 | 47/49 | 47/49 | none (asked nothing) |
| 10 | 548 | 596 | 398 / 452 | 50/52 | 50/52 | 1, 2, 3, 5 |

Each lane fails one Day 1 test from request 1 on, a rule the Day 1 change requests leave to a question: lane A "joining the queue of a reserved tool" (`step_02`), lane B "fees after the tool comes back" (`step_03`). From request 6 both lanes also fail the same backlog test: an overdue loan can still be renewed. Only request 6's answer card states that rule; lane A was never told it, and lane B asked only how the new date is counted, so the card line that states it was not sent. No test that passed after one request failed after a later one, so neither lane broke a behaviour it had built.

`f1` spent 36 premium requests: 12 in lane A's one session, 24 across lane B's sessions. Two earlier attempts were stopped and voided for harness faults, and spent 23 more. In the first, a reply to lane B that began with a card line was rejected by the CLI as an unknown flag, so lane B built nothing in those steps. In the second, a session cut short by a sign-in timeout was recorded as finished. The harness now sends the prompt as one `--prompt=` argument, stops the run when the CLI rejects a call before it starts, and retries a session that lost the sign-in once, like a network error.
