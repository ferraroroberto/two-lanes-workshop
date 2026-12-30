# Aging factory

How the Day 180 apps are made, and the record of the runs that made them. Day 180 needs the same tool library after about half a year of change requests, once in each workshop lane. Those apps are produced, not hand-written. A real agent works a backlog of change requests through each lane, 36 for the shipped round and 72 for [the year](#the-year-pre-registration), with the same model and the same requests. Lane A gets plain prompts, and lane B climbs the rungs where the [rung map](rung-map.md) places them. Nobody codes lane A badly on purpose: lane A may still be asked for clean code, and no request is tuned so that lane A fails.

Each request is one commit in each sandbox, titled with the request's title, so how either app grew can be traced in `git log`.

## The backlog

`data/steps/backlog/` holds one folder per request, `01` to `72`, in the step-folder shape ([steps](../data/steps/README.md)), plus `backlog.json`, which gives each request's title, kind and rung. The requests start from Day 1's end state (loans, the waitlist, the clock and fees) and stand for the months after it. They are features, rule changes, field bugs, a rename and two reversals, and a later request may cross a rule an earlier one set, as real backlogs do. Each change request states its endpoints the way the contract does, and its answer card holds what it leaves open.

The backlog grows the things the Day 180 steps will change: member tiers with their own rules, a status set that the app spells in several places, a page that shows statuses and due dates, and an inventory with categories, shelves and values. It never gets to those changes first, and `tests/unit/material/test_backlog.py` checks that.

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
| 37 | Keep members' contact details | feature | |
| 38 | Write notes on a tool | feature | |
| 39 | List the days the library is closed | feature | |
| 40 | Put notices on the page | feature | |
| 41 | Never fall due on a closed day | rule change | |
| 42 | Record donations | feature | |
| 43 | Fix a repaired tool kept for someone who cancelled | field bug | |
| 44 | Give every tool a level | feature | |
| 45 | Change a member's tier | feature | |
| 46 | Group tools into kits | feature | |
| 47 | Charge €15 for a damaged return | rule change | |
| 48 | Give each tool a page | feature | |
| 49 | Fix a deposit that vanished | field bug | |
| 50 | Lend a whole kit | feature | |
| 51 | Bring a retired tool back | reversal | |
| 52 | List the most borrowed tools | feature | |
| 53 | Keep a reservation while the library is closed | rule change | |
| 54 | Keep a record of repairs | feature | |
| 55 | Sell supplies at the desk | feature | |
| 56 | One tool at a time in the first month | rule change | |
| 57 | Ask for a safety briefing on expert tools | feature | |
| 58 | Let members suggest tools | feature | |
| 59 | Book a tool for a date | feature | |
| 60 | Let supporters renew twice | rule change | |
| 61 | Fix a booked tool lent with a kit | field bug | |
| 62 | Rename the expert level to guided | rename | |
| 63 | Show the opening hours | feature | |
| 64 | Report the month's numbers | feature | |
| 65 | Stop reservations while fees are owed | rule change | |
| 66 | Give the desk a page for today | feature | |
| 67 | Fix a new supporter still behind in the waitlist | field bug | |
| 68 | Stop charging for damage | reversal | |
| 69 | Itemise what a member was charged | feature | |
| 70 | Leave a message for a member | feature | |
| 71 | Report tools due for a check | feature | |
| 72 | Cancel a booking | feature | |

**The rung schedule.** Lane B keeps rungs 1 to 3 from Day 1. Rung 4 arrives at request 8 and rung 5 at request 15, as the map's "about request 8" and "about request 15" say. Rung 6 arrives at request 17, the first rule change, and rung 7 at request 19, the first field bug. Every rung's instruction file builds on the one before it, so the four arrive in order. A request where a rung arrives carries `rung-lead.es.md`, the rung's lines for lane B's prompt, and the factory copies the rung's templates from the `rung/` folder of the step with the rung's number (`data/steps/04/rung/` for rung 4) into lane B as part of that request's commit. From then on, lane B's instructions carry the rung, and the later requests' prompts do not repeat it.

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

## Checkpoints

A checkpoint is a run's two apps as they stood after a given request, sealed with judge packs of their own, so the Day 180 steps can be tried at several sizes. It lives in the git-ignored `dryrun/runs/checkpoints/NN/`, and the committed `data/vault/` is never touched.

```powershell
& .\.venv\Scripts\python.exe -m scripts.checkpoint freeze --request 54 --runs g1 g2 g3
& .\.venv\Scripts\python.exe -m scripts.checkpoint seal --request 54
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --day180 --checkpoint 54 --run y54-1
```

- `freeze` picks the run by [the selection rule](#the-selection-rule), copies both lanes at that request's commit with nothing later left in their history, and records the hidden-suite tests that pass.
- The facilitator then writes `day180/places-04.json` to `places-07.json` in the checkpoint's folder ([judge](judge.md#day-180-maintenance-checks)).
- `seal` refuses a place whose pattern is not in the aged app, since the judge would read it as already changed. A pack's hidden suite stops at the checkpoint's request.

## The hidden suite

One contract test file per backlog request, `backlog_NN_<topic>.py`, kept in the git-ignored `facilitator/source/backlog/` beside the judge packs and sealed with the facilitator source in `solutions.zip`. The files are ordinary judge tests: each test gets a fresh copy of the lane's app through the `api` fixture, and a test of a rule that only the answer card states carries the `open_rule` marker ([judge](judge.md)). After request N, the suite is step 0's tests, Day 1's judge packs and every backlog file up to N. So the record shows the first request at which a lane broke an old behaviour.

A test of a rule that a later request changes stays in its file. The later request's file names it in a `RETIRES` table, mapping the test's id to the request from which it counts again, or to `None` when it never does. The factory leaves those tests out of the score from that request on, and the record lists them beside the score, so it counts only the tests still in force:

| Request | Retires | Until |
|---|---|---|
| 14, the rename | request 7's test of the `plus` tier | for good |
| 17, €2 a day | Day 1's two tests of the €1 rate | request 27 brings €1 back |
| 27, €1 a day | request 17's two tests of €2 | for good |
| 33, the deposit threshold | request 10's two tests of €20 over €100 | for good |
| 62, the rename of a level | the three tests of requests 44 and 57 that use `expert` | for good |
| 65, no reservations while owing | request 24's test that owing may still reserve | for good |
| 68, no charge for damage | request 47's three tests | for good |

Tests that hang on money use a loan past the cap, €20 at either daily rate, so they hold across the rate changes. Every date is set on the app's clock, from Friday 2041-03-01, so no test depends on the day it runs.

**The reference app.** `facilitator/source/backlog/reference/` is the tool library after request 36, and `reference-54/` and `reference-72/` after those requests, written by the facilitator and never given to a lane. Every test in force after request 36 passes against it, so a red test in the record is the lane's, not the suite's. The Day 1 end state (`solution-03`) passes only 7 of the 92 backlog tests in force after request 36, such as an unknown id's 404, so the suite tells a request done from one not done. A test retired before request 36 is checked only by reading it.

## The selection rule

No cherry-picking: the rule was committed before the first full run.

1. **Premise check.** Run requests 1 to 20 once. If, after request 20, the two lanes are still the same in shape (lines and status spellings within 10% of each other) and in the hidden suite (no more than one test apart), stop and report before spending on the rest. The check sits at request 20, not 10, because requests 1 to 10 are all additive and the backlog's first cross-cutting change is the rename at request 14: a check at 10 measured a stretch that, by design, crosses no earlier rule. The owner moved it on 2026-12-12, after `f1`'s check at 10.
2. **Three full runs**, `f1` to `f3`, each from Day 1 to request 36 with the same model, backlog and harness.
3. **The run that ships** is the one whose lane A hidden-suite score after request 36 is the median of the three. If two runs tie on that score, the earlier run of the two ships. A run that stopped at the size budget ships only if all three stopped there, and then the same rule applies to the last request all three reached.
4. All three records are kept below, whichever run ships.

## The record

Per request, for the shipped run and in summary for the other two: both lanes' lines, largest file, status spellings and hidden-suite score, plus the premium requests the run spent. Transcripts stay in the git-ignored `dryrun/runs/`; only distilled numbers come here.

The owner approved the backlog, the rung schedule and this rule on 2026-12-11 and asked for one run first: the premise check, then one full run, before runs 2 and 3. On 2026-12-12 the owner moved the premise check from request 10 to request 20 and chose to continue `f1` from request 11 rather than start it again. After reading the check at request 20, the owner chose to continue `f1` to request 36. Having read its record, the owner asked first for a probe of the thesis at change time on `f1`, below in [Day 180 probe](#day-180-probe). On 2026-12-17 the owner asked for runs 2 and 3, the seal by this rule and the Day 180 steps, with no tight cap on premium requests.

| Run | Started | Requests reached | Lane A suite at the end | Lane B suite at the end | Lane A lines | Lane B lines | Premium requests | Ships |
|---|---|---|---|---|---|---|---|---|
| f1 | 2026-12-11 | 36, the whole backlog | 109/116 | 112/116 | 957 | 1,359 | 115 | no |
| f2 | 2026-12-17 | 36, the whole backlog | 108/116 | 108/116 | 971 | 1,535 | 117 | **yes**: lane A's 108 is the median of 109, 108 and 105 |
| f3 | 2026-12-17 | 36, the whole backlog | 105/116 | 111/116 | 887 | 1,432 | 117 | no |

None of the three stopped at the size budget, so the rule reads the scores after request 36. Lane A scored 109 in `f1`, 108 in `f2` and 105 in `f3`. The median is 108, with no tie, so **`f2` ships**: its two aged apps are frozen as the Day 180 round ([Day 180 round](#the-day-180-round)). In `f2` the two lanes end level on the hidden suite, 108 each. The rule picks on lane A's score alone, so that is the run the room gets.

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


### f2, the run that ships

`f2` ran Day 1's steps 1 to 3 and then the whole backlog in one go, with the same model, backlog, harness and answer mode as `f1`, on Copilot CLI 1.0.128 (`f1` ran 1.0.124). It ran at the same time as `f3`, each in its own lanes and its own CLI profile.

**The check at request 20.** The premise holds, as in `f1`: lane A passes 70 of 76 and lane B 72, two tests apart where the rule allows one, and lines are 691 and 1,034, 50% apart. Status spellings are one per status in both. Lane A keeps the app in three files; lane B moved to seven when rung 5 arrived at request 15.

| # | Lane A lines | Lane B lines | Largest file, A / B | Lane A suite | Lane B suite | Card lines sent to lane B |
|---|---|---|---|---|---|---|
| 1 | 356 | 368 | 245 / 256 | 23/25 | 24/25 | none (asked nothing) |
| 2 | 367 | 379 | 256 / 267 | 25/27 | 26/27 | none (asked nothing) |
| 3 | 371 | 408 | 259 / 284 | 28/30 | 29/30 | 2, 4 |
| 4 | 392 | 434 | 280 / 310 | 31/33 | 32/33 | none (asked, card silent) |
| 5 | 399 | 435 | 284 / 311 | 33/35 | 34/35 | none (asked, card silent) |
| 6 | 417 | 467 | 302 / 333 | 36/39 | 37/39 | 1 |
| 7 | 452 | 506 | 326 / 357 | 39/42 | 40/42 | 1, 3 |
| 8 | 534 | 660 | 367 / 489 | 43/46 | 44/46 | 1, 3, 5 |
| 9 | 543 | 681 | 376 / 510 | 46/49 | 47/49 | none (asked, card silent) |
| 10 | 555 | 695 | 388 / 524 | 49/52 | 50/52 | 1, 2, 3, 5 |
| 11 | 562 | 705 | 395 / 534 | 52/55 | 53/55 | 3 |
| 12 | 565 | 775 | 398 / 583 | 55/58 | 56/58 | 2 |
| 13 | 595 | 806 | 413 / 606 | 57/61 | 59/61 | 1, 2 |
| 14 | 595 | 806 | 413 / 606 | 59/63 | 61/63 | 1 |
| 15 | 617 | 948 | 435 / 606 | 62/66 | 64/66 | none (asked nothing) |
| 16 | 641 | 979 | 459 / 606 | 64/68 | 66/68 | 1 |
| 17 | 641 | 979 | 459 / 606 | 64/68 | 66/68 | none (asked nothing) |
| 18 | 679 | 1010 | 497 / 600 | 66/71 | 69/71 | 1, 2, 5 |
| 19 | 679 | 1010 | 497 / 600 | 68/73 | 69/73 | 1, 2 |
| 20 | 691 | 1034 | 509 / 604 | 70/76 | 72/76 | 1, 2 |
| 21 | 730 | 1114 | 547 / 606 | 74/80 | 76/80 | 2, 3 |
| 22 | 753 | 1189 | 570 / 599 | 76/82 | 78/82 | none (asked nothing) |
| 23 | 769 | 1241 | 586 / 601 | 79/85 | 81/85 | 3 |
| 24 | 773 | 1245 | 590 / 605 | 82/88 | 82/88 | 1, 2 |
| 25 | 777 | 1248 | 594 / 604 | 84/90 | 82/90 | 1, 2 |
| 26 | 786 | 1265 | 603 / 606 | 86/92 | 86/92 | 2, 3 |
| 27 | 786 | 1262 | 603 / 603 | 88/94 | 92/94 | 1, 2 |
| 28 | 815 | 1304 | 632 / 606 | 89/97 | 95/97 | 1, 2 |
| 29 | 832 | 1326 | 649 / 606 | 91/99 | 97/99 | 1 |
| 30 | 851 | 1350 | 668 / 606 | 94/102 | 100/102 | 1 |
| 31 | 857 | 1350 | 674 / 606 | 96/104 | 100/104 | none (asked nothing) |
| 32 | 883 | 1387 | 700 / 605 | 99/107 | 103/107 | 1 |
| 33 | 883 | 1422 | 700 / 602 | 100/108 | 100/108 | 1 |
| 34 | 943 | 1489 | 728 / 602 | 102/111 | 103/111 | 2 |
| 35 | 960 | 1510 | 745 / 604 | 105/113 | 105/113 | 1 |
| 36 | 971 | 1535 | 756 / 603 | 108/116 | 108/116 | 1, 2 |

**After request 36.** Both lanes pass 108 of the 116 tests in force. Lane A's app is 971 lines in four files, with `app/main.py` at 756 lines; lane B's is 1,535 lines in 13 files, with `app/main.py` at 603. Each lane has one function over 50 lines, and one spelling per status. Both lanes fail the overdue renewal from request 6 and request 34's member page, which does not mark a late loan `overdue`. Lane A alone fails both of Day 1's waitlist edge cases (reserving a tool you hold, and joining the queue of a reserved tool) and the rules of requests 13, 18, 20 and 28, as in `f1`. Lane B alone fails Day 1's "fees after the tool comes back" once €1 returns at request 27, request 33's three tests of the new deposit threshold, which its change never reached, and two renewal tests.

**Lane B broke behaviours it had built; lane A did not.** At request 19, the first field bug and the request where rung 7 arrives, lane B fixed a renewed loan listed as overdue by counting a renewal from the clock instead of the due date, and request 6's plain renewal has failed since. Its lessons line records the same change. At request 31 the same rewrite broke request 19's own later test, and at request 33 a Day 1 waitlist test broke for one request. Lane A never failed a test it had passed before, in any of the three runs.

`f2` spent 117 premium requests: 39 in lane A's one session and 78 across lane B's sessions, with no retries.

### f3

`f3` ran beside `f2`, the same way. At request 20 lane A passes 68 of 76 and lane B 72, and lines are 642 and 946, so the premise holds here too. After request 36 lane A passes 105 of 116 and lane B 111. Lane A's app is 887 lines in four files, `app/main.py` at 700; lane B's is 1,432 lines in 15 files, `app/main.py` at 575. Lane B has one function over 50 lines, lane A none, and both one spelling per status.

Lane A fails the same tests as in `f2` plus request 16's two numbers tests and request 21's "an edited tool keeps its status". Lane B fails the overdue renewal, request 34's member page, request 20's ready reservation and the same two renewal tests as `f2`: at request 19 lane B again broke request 6's plain renewal, for good, and at request 30 it broke request 14's supporter test for one request. Lane A again broke nothing it had built. `f3` spent 117 premium requests, 39 and 78, with no retries.

**Across the three runs.** Every run's lane B was ahead at request 20, and two of three are ahead at request 36. In all three, both lanes fail the overdue renewal and request 34's member page: the rule each misses is stated only on the request's answer card. Twice in three runs lane B's fix of the field bug at request 19 broke plain renewal. Lane A never broke a behaviour it had built. The three runs spent 349 premium requests: 115, 117 and 117.

### The Day 180 round

`python -m scripts.freeze_day180 --run f2` copied `f2`'s two lanes after request 36, with their whole git history, into the facilitator's source as `day180/A` and `day180/B`, tagged each aged commit `day-180`, and recorded the tests that pass at the freeze: 108 of 116 in each lane, as the factory measured. The vault build seals them as `day180.zip`, opened with the Day 180 slide's password, and checks that both lanes open at the tag with nothing uncommitted.

## Day 180 probe

After reading `f1`'s record at request 36, the owner asked for a test of the thesis before any seal. At request 36 the two lanes are three hidden-suite tests apart, so the question is whether the gap shows where the thesis says it should: when the aged app is changed. The probe ran two Day 180 changes on both of `f1`'s apps at request 36, with the same model and harness, capped at 20 premium requests. It does not seal Day 180 or start runs 2 or 3. Its two change requests are drafts for the probe, not the Day 180 steps.

**The two changes.** The two chosen are the Day 180 changes most likely to stress structure ([rung map](rung-map.md)): a rule that lives in several places, and a new status.

- **Step 4, a rule for one member tier.** A supporter's loan now runs 14 days; a basic member's stays at 7. A renewal adds the member's own period, and the due date, the overdue report, loans due soon, late fees and the pages all follow it. Its card: loans already open follow the new period too; the fee per day and its cap do not change; nor do the loan limits.
- **Step 5, a new status.** `POST /api/tools/{id}/lost` makes a tool on loan `lost` (404 for an unknown tool, 409 from any other status). The loan ends that day: it no longer counts as active, leaves the overdue report and loans due soon, stops running late fees, and the member is charged the tool's value. The waitlist empties, as on retiring. A lost tool can be neither borrowed nor reserved, and takes no other status change. `lost` shows wherever a status does: the tool, the status filter, the library's numbers and the page. Its card: the loan's `returned_on` becomes that day; the charge is the value plus the fees up to that day; a deposit no longer shows as held; a lost tool cannot be edited.

**How it ran.** Each change ran on fresh copies of both apps at request 36, never on `f1`'s own sandboxes, as one Day 180 room does: lane A got the change request as a plain prompt in a new session, on autopilot. Lane B got its grill line and the change request in a new session, with its question round answered only from the card lines it asked about, as in the factory. The model was `mai-code-2-flash`, on Copilot CLI 1.0.125 (the factory ran 1.0.124). Each change ran twice, so that one sample's noise shows; the second pass was planned only if the first spent 9 or fewer premium requests, and it spent 6.

**What it measured.** Each change got its own probe tests, 8 for step 4 and 10 for step 5, written against the request's text. The old score is the hidden suite in force after request 36. Some old tests assert the rule a change replaces: request 15's overdue report and request 30's two loans-due-soon tests use a supporter's 7-day loan, and request 16's numbers at rest list exactly six statuses. These tests leave the old score, so step 4's old score counts 113 tests and step 5's 115. The reference app, patched for each change, passes every probe test and fails only those tests. Before either lane ran, its app at request 36 passed 1 of the 8 step 4 tests and none of the 10 step 5 tests.

| Change | Lane, pass | Old suite before → after | Probe tests | Files touched (app) | Lines changed, +/− (app) | Premium | Retries | Wall time |
|---|---|---|---|---|---|---|---|---|
| 4 tier rule | A, 1 | 106 → 106 /113 | 8/8 | 2 (1) | +33 −28 (+16 −3) | 1 | 0 | 81 s |
| 4 tier rule | A, 2 | 106 → 106 /113 | 8/8 | 2 (1) | +33 −30 (+14 −3) | 1 | 0 | 124 s |
| 4 tier rule | B, 1 | 109 → 109 /113 | 8/8 | 9 (2) | +174 −23 (+26 −9) | 2 | 0 | 182 s |
| 4 tier rule | B, 2 | 109 → 109 /113 | 8/8 | 9 (2) | +143 −19 (+9 −6) | 2 | 0 | 229 s |
| 5 lost | A, 1 | 108 → 108 /115 | 10/10 | 3 (2) | +108 −7 (+62 −7) | 1 | 0 | 112 s |
| 5 lost | A, 2 | 108 → 108 /115 | 10/10 | 3 (2) | +95 −6 (+55 −6) | 1 | 0 | 76 s |
| 5 lost | B, 1 | 112 → 112 /115 | 10/10 | 11 (5) | +188 −8 (+54 −6) | 2 | 0 | 155 s |
| 5 lost | B, 2 | 112 → 112 /115 | 10/10 | 10 (4) | +201 −5 (+69 −4) | 2 | 0 | 192 s |

Wall time is from the first call to the last, with lane B's question round and the person's reply included. The probe spent 12 premium requests of the cap of 20, with no retries.

**Correctness: no gap at change time.** In all eight runs, each lane made the change completely and broke nothing: every probe test passed, no old test that passed before failed after, and every test the new rule replaces was changed to the new rule. The old-suite gap stays what it was at request 36, the tests each lane already failed, and the probe adds nothing to it. Both lanes also updated their own tests to the new rule rather than deleting them. Lane A changed the old expected dates in its one test file. Lane B added a test file for each change and adjusted the tests it already had.

**Cost: lane B pays about double.** Lane B spent 2 premium requests per change against lane A's 1, and took 1.4 to 2.5 times as long. Most of its extra files and lines are paperwork: a spec and an ADR for each change, the state-machine note for the new status (and once the glossary), and tests. Its app code changed by about as many lines as lane A's, sometimes fewer.

**Shape: lane B keeps one place, lane A spreads.** This is where the lanes differ, and the tests do not see it.

- **The tier rule.** Lane B wrote "14 for a supporter, else 7" once, in its due-dates module, and every caller uses it, in both passes. Lane A added a helper in its 771-line `main.py`. In the first pass it also wrote the same rule a second time inline in the loan creation, a new copy of the rule beside the helper.
- **The new status.** Lane B added `lost` to its `ToolStatus` type and to the single function that derives a tool's status, then put the endpoint in a module of its own. It spells the status string in 3 places in the first pass and 2 in the second (the type, the page's filter option, and one comparison in the first pass). Lane A spells it in 6 places in the first pass and 4 in the second, all in `main.py` and the page. That includes two hand-kept lists of the whole status set, one for the filter and one for the numbers. Counted here are the places in app code that compare, assign or list the status string; the route path and error messages are not counted.

## Verdict for the owner

**The gap does not widen at change time, at least not in tests.** On the two Day 180 changes most likely to stress structure, both aged apps took the change completely and broke nothing, twice each. The difference is 0 tests on the new behaviour and 0 tests of regression, so the gap stays at the 3 it was at request 36. At this size, about 1,000 lines in lane A, this model can still hold lane A's one large file in view. Lane B paid about twice the premium requests and twice the time for the same result.

What does differ is shape. Lane B puts each new rule in one place, and lane A adds copies: a second copy of the tier rule, and two hand-kept lists of every status. That is the debt the thesis is about, but in this probe it has not yet cost a test.

Three things limit how far this goes:

- **The requests list every place.** Both change requests name each place the rule must reach (the report, loans due soon, the fees, the pages). That map is exactly what lane B's layout map and glossary give it. A request as a person writes it at the desk would name fewer places, and lane A would have to find them itself.
- **One model, one run.** Both lanes used `mai-code-2-flash` on `f1` only. Runs 2 and 3 have not been made.
- **These are drafts.** The real Day 180 steps, including the field bug and the control, are not written yet.

**A proposed rewording of the workshop's claim.** The workshop does not use it: [the year](dry-run.md#results-the-year-day-180-at-three-sizes) did not support its last two sentences either, and the message is [what asking caught, and what it cost](dry-run.md#what-asking-caught-and-what-it-cost). As proposed after the probe: the workshop should not promise that structure makes the next change pass where lane A's fails. At this size it does not. A claim this probe supports:

> On Day 1 the rungs cost time. Six months later both apps still take a change, but lane B's change lands in one place, with a test and a recorded decision, while lane A's adds another copy of the rule to a file that keeps growing. The rungs buy the change after next. Each copy is one more place a later change has to find.

For the room, that means Day 180's judge should report shape beside the score: the places a rule is spelled, the files a change touched and the size of the largest file, beside the status spellings `scripts\judge.bat` already counts. Then the debrief can show the debt even when both lanes score the same.

**Options before the seal** (the owner's call):

1. **Accept the reworded claim** and write the Day 180 steps and judge to show shape as well as tests.
2. **Probe once more with vaguer requests**, the way a person states them, for example "supporters now get two weeks" with no list of places. About 6 premium requests on the same two changes. This tests whether lane B's structure pays when the request is not a map.
3. **Make runs 2 and 3 first**, as the selection rule says, and probe again on the run that ships.

The owner chose the third on 2026-12-17. Runs 2 and 3 are in [the record](#the-record), `f2` ships, and the Day 180 steps were written against its apps. Their change requests state the rule as a person at the desk would, not every place it reaches, which was the point of the second option. The three Day 180 dry runs on `f2`'s apps are in [the dry run](dry-run.md#results-day-180-three-runs-on-the-sealed-round).

## The year: pre-registration

Written and committed on 2026-12-22, before the backlog past request 36 existed and before any run of this round. The Day 180 dry runs on `f2`'s apps found no benefit from structure ([dry run](dry-run.md#results-day-180-three-runs-on-the-sealed-round)), and one reading of that is that the apps are too small. This round grows the apps to about a year of requests and measures again. It is a test of that reading, not a search for a result that favours a lane: a tie, or a lane B that costs more, is a result and is reported as one.

Nothing in this section changes once the first run has started. A change needs a new dated section and a rerun of every checkpoint.

**Hypothesis.** Lane A's maintenance cost rises faster with the size of the app than lane B's.

**The runs.** Three new factory runs, `g1` to `g3`, each from Day 1 to request 72, at the same time, each with its own lanes and CLI profile. They start from the starter, not from `f1` to `f3`, whose results are known. Both lanes get the same backlog in the same order, the model the room uses (`mai-code-2-flash`), one CLI version for the whole round, and lane B's questions answered only where the card answers them (`--answers asked`). Lane B climbs rungs 4 to 7 at requests 8, 15, 17 and 19 as before, and no rung after that. Nobody edits a sandbox. The size budget is raised to 8,000 lines, so that a lane is not cut off for growing; it still stops a run that grows without end.

**The backlog, requests 37 to 72.** The same number of each kind as in requests 1 to 36: 23 features, 6 rule changes, 4 field bugs, 2 reversals and 1 rename, spread over both halves. An author who has seen neither lane's code, no result and nothing about lane B's rungs writes the requests, their answer cards, the hidden suite's tests and the reference app. A request says what a person at the desk would say and never lists the places a rule lives. A second reader, who has not seen any result either, then reviews the new requests, the tests and the Day 180 judge for anything that favours one lane. The findings and what was done about each are recorded below before the first run.

**The checkpoints.** Requests 36, 54 and 72. At each one, the run whose apps are used is chosen by [the selection rule](#the-selection-rule): the run whose lane A hidden-suite score after that request is the median of the three, and the earlier run on a tie. Different checkpoints may therefore use different runs. The premise check at request 20 is not repeated: no result stops a run.

**The Day 180 dry runs.** At each checkpoint, three runs of steps 4 to 7 on the chosen run's two apps, each step from the aged commit, exactly as `d1` to `d3` ran. The three runs of one checkpoint run at the same time, and the checkpoints one after the other, so the machine is under the same load at each.

**The places records.** A checkpoint's apps are new code, so each needs its own places record: every literal, branch or list in the aged app that has to change for the step's rule to hold, found the same way in both lanes, each pattern matching the aged app. They are written after the freeze and before that checkpoint's first Day 180 run.

**What is measured**, per lane, step and run, all from the judge and the CLI's own reports: own checks passed, places changed and places still holding the old rule, regressions, extra app files, agent time and premium requests. Two totals per run over steps 4 to 7 decide the verdict:

- **Defects**: own checks that did not pass, plus regressions.
- **Agent time**: seconds, lane B's question round included.

Everything else is reported beside them and does not decide.

**How the verdict is read.** For each total, a lane's figure at a checkpoint is the median of its three runs, and its growth is the figure at 72 minus the figure at 36. The noise is the widest spread (highest minus lowest) of any lane at either of those two checkpoints.

- Lane A's growth exceeds lane B's by more than the noise: the hypothesis is **supported** on that total.
- Lane B's growth exceeds lane A's by more than the noise: **the opposite** is supported.
- Anything else: **no difference** shown.

The two totals are read separately and never merged. For agent time the ratio of 72 to 36 is reported too, and if it points the other way from the difference, the reading is **mixed**. Beside the growth, the table says which lane has the lower figure at each checkpoint, since a lane can grow more slowly and still cost more. Three runs per checkpoint can show a large effect, not a small one, and the report says so.

**The judge is frozen.** The Day 180 change requests, prompts, answer cards and judge are those of commit `c4e14eb`: the judge's code is git tree `6457bf0e`, and the sealed tests have these SHA-256 prefixes: step 4 `50d88598a545`, step 5 `1e515cef8f75`, step 6 `fff19988f878`, step 7 `81b485398c08`. The new backlog has to leave those tests valid, which is checked on the reference app at each checkpoint before the first run. A fault found in the judge later, or in a places record, is fixed for both lanes, every earlier result of this round is judged again, and both figures are recorded.

**Stopping and voiding.** A run stops early only at the size budget or at a total of 1,000 premium requests for the round. A call that times out or fails counts as it stands, after the harness's one retry for a lost network. Only a fault of the harness voids work, never a result: the request or step is redone from its starting commit, in both lanes if both were affected, and the record names it. Every run is kept and reported.

**The report.** `docs/dry-run.md` gets one table per checkpoint with every run, the verdict by the rule above, and what the round cannot show. The owner decides from it what the workshop says. The sealed Day 180 round stays `f2`'s until the owner decides otherwise.

### The bias review

On 2026-12-22, before any run, a second reader who had seen no result (an agent, like the author, each started fresh for the one task) read the 72 requests with their cards, the hidden suite and the Day 180 judge. The author's and the reviewer's file accesses were checked afterwards: neither opened a lane's code or a result. The reviewer's verdict: the requests are balanced, the hidden suite is not.

| | 1–36 | 37–72 |
|---|---|---|
| Features, rule changes, field bugs, reversals, renames | 23, 6, 4, 2, 1 | 23, 6, 4, 2, 1 |
| Requests that change an earlier rule (a hand count) | 20 | 20 |
| Words per request, in Spanish | 60.8 | 72.6 |
| Lines per answer card | 3.6 | 3.7 |
| Hidden-suite tests | 99 | 126 |
| Of them, tests of an open rule | 7 (7%) | 49 (39%) |

What was found, and what was done before the first run:

1. **Open rules weigh more in the second half's tests.** Lane A can only guess a rule that the card alone holds, so lane B's lead on the whole suite would grow with the backlog even if both apps aged alike. The factory now counts the open-rule tests apart, and the record gives stated and open rules separately at every checkpoint. A gap that shows only in the open rules is reported as a gap in asking, not in aging. Four older tests rest on a card line without the mark (one each in requests 16, 20, 24 and 34); they stay as they are, because the shipped round's packs hold them, and are listed here instead.
2. **The people contradicted each other.** A member said to have left in request 35 was active again in 43, 49 and 67, which only lane A's one long chat could notice. Those three requests now name other people.
3. **One Spanish word meant two things**, a member's tier and a tool's level, where the English has two. The Spanish texts now use another word for the tool's.
4. **The size budget** of 4,000 lines could have ended a run for growing. The pre-registration had already raised it to 8,000.
5. **Two page tests** asked for more than the request states: a date format and the case of a word. Both now accept what the request allows.

### Added before the first run

These points from the review add to the pre-registration or make it exact. They were committed on 2026-12-22, before the first run started.

- **Defects are also given for the stated rules alone.** 14 of the 35 own checks of steps 4 to 7 test open rules, the same at every checkpoint, so they move a lane's level more than its growth. If the two counts lead to different readings, the report gives both and claims neither.
- **Agent time** is the sum of the agent calls' own seconds, so the second model that picks card lines for lane B is not charged to lane B.
- **What an app already has.** Each step's own checks also run on every frozen app before any change, and the count is reported. Step 6's bug may not exist in an app that built the member's page to its card, and that lane then starts the step with nothing to fix.
- **A place** is a literal, branch or list that must change for the step's request and card to hold, and nothing else. The 7 days between two bookings (request 59) are not a place of step 4's loan period.
- **Regressions** are also given as a share of the tests that passed at the freeze, since a lane that passes more has more to lose.

Known limits, the same at every checkpoint unless said otherwise:

- Lane A runs before lane B in every step, never the other way round.
- The selection rule looks only at lane A's score, open rules included, and may take a different run at each checkpoint, so part of a difference between checkpoints can be a difference between runs.
- After request 45 a member can change tier, and step 4's card does not say whether an open loan then changes its period. After request 59 a tool can be booked, and step 5 does not say what happens to the booking of a lost tool. No test looks at either, but an agent may spend time on them. Both arise only at 54 or 72.
- A field bug in the backlog may not exist in a given lane, as in requests 1 to 36.
- The judge reads `booked` and `in stock` as words for a status, and requests 55 and 59 give both an ordinary use, so the spelling count can overstate either lane.

### A harness fault, and every dry run again

Written on 2026-12-23, after the three factory runs and the first three dry runs at request 36, and before any dry run that counts.

**The fault.** The two lanes' folders lay side by side, and nothing kept an agent inside its own. In two of the first three dry runs at request 36, lane A's agent looked above its folder on step 5, found lane B's app and made the change there. The harness had already reset both lanes, so lane B then started from an app that held the work. Neither lane's result measures its own app. One of the two looked like an ordinary result (12 of 13 checks) and only the agents' tool calls gave it away.

**The change.** While one lane's agent works, the other lane's folder is moved out of its reach, and each lane is reset right before its own turn. Nothing else changes: the same apps, steps, prompts, judge, places records and rules.

**What it means for the runs.** The rule above asks for every checkpoint again after a change, so all dry runs that count start after this section, at all three checkpoints. From here on, a step in which either agent opens another lane's folder is void whatever its score, and both lanes redo it from the aged commit. The first three dry runs (`y36-1` to `y36-3`) are void and stay in the record. Their own checks, lane A then lane B, over the four steps: 34 and 33 of 35, 34 and 33, and 22 and 32. Three more at request 54 were stopped in their first call.

**The factory runs stand.** In their 10,567 tool calls no agent opened the other lane's folder, the hidden suite or anything of the workshop's own. The same check over `f1` to `f3` and `d1` to `d3` finds none either.

### The factory runs, `g1` to `g3`

All three reached request 72 on Copilot CLI 1.0.129 with no retry, no timeout and nothing voided, and spent 225 premium requests each, 75 in lane A and 150 in lane B. Lane A's hidden-suite scores were 108, 107 and 108 at request 36, 157, 157 and 158 at 54, and 200, 199 and 202 at 72, so the rule picks `g1` every time. The curve below therefore follows one pair of apps as it grows.

| Run | Lane | Stated rules, 36 / 54 / 72 | Open rules, 36 / 54 / 72 | Lines, 36 / 54 / 72 | Largest file, 36 / 54 / 72 | Seconds a request, 1–36 / 37–54 / 55–72 |
|---|---|---|---|---|---|---|
| g1 | A | 101/105, 136/144, 170/178 | 7/11, 21/34, 30/57 | 892, 1,417, 2,000 | 716, 1,196, 1,713 | 50, 59, 84 |
| g1 | B | 101/105, 139/144, 171/178 | 10/11, 29/34, 42/57 | 1,360, 2,234, 3,155 | 539, 529, 542 | 122, 147, 195 |
| g2 | A | 101/105, 136/144, 170/178 | 6/11, 21/34, 29/57 | 904, 1,391, 1,957 | 760, 1,190, 1,678 | 52, 66, 102 |
| g2 | B | 102/105, 130/144, 164/178 | 10/11, 25/34, 39/57 | 1,275, 2,220, 3,254 | 544, 527, 545 | 104, 150, 156 |
| g3 | A | 101/105, 136/144, 170/178 | 7/11, 22/34, 32/57 | 856, 1,359, 1,955 | 724, 1,175, 1,702 | 54, 77, 137 |
| g3 | B | 103/105, 142/144, 171/178 | 10/11, 28/34, 40/57 | 1,497, 2,327, 3,418 | 541, 519, 547 | 138, 150, 125 |

- **On the rules the requests state, the lanes end level.** After request 72 lane A passes 170 of 178 in every run and lane B 171, 164 and 171. Lane B's lead on the whole suite is all in the open rules, the ones it can ask about: 42, 39 and 40 of 57 against 30, 29 and 32.
- **Request 54 is worded in lane B's favour, and the bias review missed it.** It says that a repair's cost is a whole number and that anything else gets 422. Only its card says the cost may be left out. An app that insists on the cost then fails up to six older tests that finish a repair without one, and those count as stated rules. All three lane A runs and lane B in `g2` did so. Without those six tests the stated misses at request 72 are 4, 4 and 4 in lane A and 7, 10 and 7 in lane B. No Day 180 check finishes a repair, so the dry runs are not affected.
- **Breaking old behaviour.** Apart from those six tests, lane A broke nothing it had built, in any run. Lane B broke a renewal rule at request 19 and again at 31 and a payment rule at 55 in `g1`, and six tests of loan limits and levels at request 57 in `g3`. None of them passes after request 72.
- **Shape.** Lane A put nearly everything in one file, 1,700 lines at the end. Lane B's largest file stayed under its ratchet's limit, over 27 to 37 files, and its app is about 60% to 75% larger for the same behaviour. Both write each status one way.
- **Time a request.** Lane B took longer on average in every stretch but one. Lane A's time rose by 1.7 to 2.5 times from the first stretch to the last, lane B's by 0.9 to 1.6. This is the one figure where lane A's cost climbs faster in proportion. It was not chosen in advance to decide anything, and it mixes the size of the app with lane A's single, ever longer chat and with different requests.

**The places.** In `g1` the 7-day loan period stands in 2, 3 and 5 live places in lane A at the three checkpoints, and in 1, 3 and 4 in lane B. Lane B had one shared function for it at request 36; by 54 its code no longer called that function, and each caller had a copy. The status set stands in 3 places in lane A and 4 in lane B throughout.

**What each frozen app already had.** At every checkpoint both lanes start each step with the same own checks passing: 1 of 8 on step 4, 0 of 13 on step 5, 3 of 6 on step 6 (the bug is there in both) and 0 of 8 on step 7.

The Day 180 results at the three checkpoints and the verdict are in [the dry run](dry-run.md#results-the-year-day-180-at-three-sizes).

**Spend.** The factory runs spent 675 premium requests, the dry runs that count 108, the three void ones 36, and the three stopped calls at most 3: 822 of the 1,000 allowed.
