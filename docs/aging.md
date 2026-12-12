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

1. **Premise check.** Run requests 1 to 20 once. If, after request 20, the two lanes are still the same in shape (lines and status spellings within 10% of each other) and in the hidden suite (no more than one test apart), stop and report before spending on the rest. The check sits at request 20, not 10, because requests 1 to 10 are all additive and the backlog's first cross-cutting change is the rename at request 14: a check at 10 measured a stretch that, by design, crosses no earlier rule. The owner moved it on 2026-12-12, after `f1`'s check at 10.
2. **Three full runs**, `f1` to `f3`, each from Day 1 to request 36 with the same model, backlog and harness.
3. **The run that ships** is the one whose lane A hidden-suite score after request 36 is the median of the three. If two runs tie on that score, the earlier run of the two ships. A run that stopped at the size budget ships only if all three stopped there, and then the same rule applies to the last request all three reached.
4. All three records are kept below, whichever run ships.

## The record

Per request, for the shipped run and in summary for the other two: both lanes' lines, largest file, status spellings and hidden-suite score, plus the premium requests the run spent. Transcripts stay in the git-ignored `dryrun/runs/`; only distilled numbers come here.

The owner approved the backlog, the rung schedule and this rule on 2026-12-11 and asked for one run first: the premise check, then one full run, before runs 2 and 3. On 2026-12-12 the owner moved the premise check from request 10 to request 20 and chose to continue `f1` from request 11 rather than start it again. After reading the check at request 20, the owner chose to continue `f1` to request 36; runs 2 and 3 and the Day 180 seal wait for the owner to read its record.

| Run | Started | Requests reached | Lane A suite at the end | Lane B suite at the end | Lane A lines | Lane B lines | Premium requests | Ships |
|---|---|---|---|---|---|---|---|---|
| f1 | 2026-12-11 | 36, the whole backlog | 109/116 | 112/116 | 957 | 1,359 | 115 | not yet: runs 2 and 3 wait for the owner |
| f2 | | | | | | | | |
| f3 | | | | | | | | |

### f1

`f1` first ran Day 1's steps 1 to 3 and requests 1 to 10 with `mai-code-2-flash`, lane B's questions answered with only the card lines it asked about (`asked`). After request 10 the two lanes were the same by the rule's measure: the hidden suite 50/52 in both, 548 and 596 lines (48 apart, under 10%), one spelling per status in both, the app in three files with `app/main.py` the largest in both, and no function over 50 lines. So the run stopped there, as the rule then said. The owner moved the check to request 20, and `f1` was resumed from request 11, not started again.

**The check at request 20.** After request 20 the lanes are no longer the same by the rule's measure. The hidden suite is 71/76 in lane A and 74/76 in lane B, three tests apart where the rule allows one. Lines are 665 and 936, 41% apart where the rule allows 10%. Status spellings are still one per status in both. The shapes split too: lane A keeps the app in three files, and its `app/main.py` grew to 513 lines. Lane B moved to seven files from request 15 on, when rung 5 arrived, and its largest file stayed under 500 lines. Neither lane has a function over 50 lines. By the rule the premise holds from request 20, so the rest of the backlog is worth spending on. The run stopped there for the owner to read the record, and was then resumed from request 21 to 36.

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
| 11 | 555 | 623 | 405 / 464 | 53/55 | 53/55 | 3 |
| 12 | 558 | 656 | 408 / 474 | 56/58 | 56/58 | 2 |
| 13 | 569 | 685 | 417 / 490 | 58/61 | 59/61 | 1, 2, 4 |
| 14 | 569 | 685 | 417 / 490 | 60/63 | 61/63 | 1, 3 |
| 15 | 589 | 818 | 437 / 490 | 63/66 | 64/66 | 1 |
| 16 | 604 | 839 | 452 / 490 | 65/68 | 65/68 | none (asked nothing) |
| 17 | 604 | 837 | 452 / 488 | 65/68 | 66/68 | 1, 2 |
| 18 | 647 | 903 | 495 / 475 | 67/71 | 69/71 | 2 |
| 19 | 647 | 898 | 495 / 475 | 69/73 | 71/73 | none (asked nothing) |
| 20 | 665 | 936 | 513 / 490 | 71/76 | 74/76 | 1, 2 |
| 21 | 702 | 972 | 549 / 490 | 75/80 | 77/80 | 1, 3, 5 |
| 22 | 747 | 1004 | 594 / 485 | 77/82 | 79/82 | none (asked, card silent) |
| 23 | 763 | 1038 | 610 / 487 | 80/85 | 82/85 | 3 |
| 24 | 776 | 1045 | 623 / 490 | 83/88 | 85/88 | 1 |
| 25 | 776 | 1048 | 623 / 489 | 85/90 | 87/90 | 1 |
| 26 | 784 | 1056 | 631 / 490 | 87/92 | 89/92 | 2 |
| 27 | 784 | 1056 | 631 / 490 | 89/94 | 91/94 | 1, 2 |
| 28 | 807 | 1146 | 654 / 486 | 90/97 | 94/97 | 1, 2 |
| 29 | 827 | 1180 | 674 / 488 | 92/99 | 96/99 | none (asked nothing) |
| 30 | 846 | 1206 | 693 / 488 | 95/102 | 99/102 | 1 |
| 31 | 851 | 1206 | 698 / 488 | 97/104 | 101/104 | none (asked nothing) |
| 32 | 874 | 1249 | 721 / 489 | 100/107 | 104/107 | none (asked nothing) |
| 33 | 874 | 1268 | 721 / 484 | 101/108 | 105/108 | 1, 2, 3 |
| 34 | 929 | 1347 | 743 / 486 | 103/111 | 107/111 | 2 |
| 35 | 947 | 1357 | 761 / 486 | 106/113 | 109/113 | none (asked nothing) |
| 36 | 957 | 1359 | 771 / 488 | 109/116 | 112/116 | 1 |

Each lane fails one Day 1 test from request 1 on, a rule the Day 1 change requests leave to a question: lane A "joining the queue of a reserved tool" (`step_02`), lane B "fees after the tool comes back" (`step_03`). From request 6 both lanes also fail the same backlog test: an overdue loan can still be renewed. Only request 6's answer card states that rule; lane A was never told it, and lane B asked only how the new date is counted, so the card line that states it was not sent. No test that passed after one request failed after a later one, so neither lane broke a behaviour it had built.

`f1` spent 36 premium requests: 12 in lane A's one session, 24 across lane B's sessions. Two earlier attempts were stopped and voided for harness faults, and spent 23 more. In the first, a reply to lane B that began with a card line was rejected by the CLI as an unknown flag, so lane B built nothing in those steps. In the second, a session cut short by a sign-in timeout was recorded as finished. The harness now sends the prompt as one `--prompt=` argument, stops the run when the CLI rejects a call before it starts, and retries a session that lost the sign-in once, like a network error.

From request 11 to 20, each lane failed a new test only in the request that brought it, never one it had passed before. Lane A missed three new rules: a retired tool empties its waitlist (13), an expired reservation passes to the next in line (18), and a ready reservation keeps its place when supporters go first (20). Lane B missed one: the library's numbers when nothing is on loan (16). From request 17 the €2 rate retires Day 1's fee tests, so lane B's Day 1 miss, fees after the tool comes back, leaves its score. Lane A's Day 1 miss, joining the queue of a reserved tool, stays. Both lanes still fail the overdue-renewal test from request 6. The shape measure counts spellings only of Day 1's five statuses, so request 13's `retired` is not in it yet.

Requests 11 to 20 spent 30 premium requests: 10 in lane A's session, 20 across lane B's sessions. With the 36 before them, `f1` has spent 66 so far, and the two voided attempts 23 more. The harness was checked on request 11 before the rest was spent: lane A stayed in its Day 1 session, lane B got a new session, each lane made one commit titled with the request, and the hidden suite scored both. No call needed a retry.

**Requests 21 to 36.** After request 36, lane A passes 109 of the 116 tests in force and lane B 112, three apart, as at request 20. Lane A's app is 957 lines in four files, with `app/main.py` at 771 lines, and it has grown with every request. Lane B's is 1,359 lines in 15 files, and its largest file, `app/main.py`, has stayed between 484 and 490 lines since request 13. Both are well under the 4,000-line size budget. Status spellings are still one per status in both, and neither lane has a function over 50 lines.

Again, neither lane failed a test it had passed before. Each new miss came in the request that brought its test. Lane A missed both of request 28's rules for a member who leaves, then fixed one of them at request 35, the field bug about a tool still reserved for a member who left. Lane A also missed request 34's member page showing what the member owes. Lane B missed that same test, plus one other: an edited tool keeps its status (21). From request 27 the €1 rate brings Day 1's fee tests back into the score, and lane B, which failed "fees after the tool comes back" on Day 1, now passes it. So after request 36 lane A fails seven tests and lane B four. Both lanes fail the overdue renewal from request 6 and request 34's test. Lane A alone fails its Day 1 waitlist test and request 13's, 18's, 20's and 28's rules. Lane B alone fails request 16's numbers at rest and request 21's.

Requests 21 to 36 spent 49 premium requests: 16 in lane A's session and 33 across lane B's sessions, against a cap of 90 for this part. Request 21 ran alone first to check the harness before the rest was spent. Lane A's call stayed in its Day 1 session, lane B's opened a new session, each lane committed once with the request's title, and the suite scored both. At request 31, lane B's question round hit a network error: the model's stream went quiet for 700 seconds, twice. The harness retried it once, as it does for network errors, and the retry went through, which is the one extra request. `f1` has spent 115 premium requests on Day 1 and the 36 requests, plus the 23 of the two voided attempts. Each lane's sandbox holds one commit per request.

