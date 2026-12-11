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

One contract test file per backlog request, `backlog_NN_<topic>.py`, kept in the git-ignored `facilitator/source/backlog/` beside the judge packs and sealed with the facilitator source. After request N, the suite is step 0's tests, Day 1's judge packs and every backlog file up to N. So the record shows the first request at which a lane broke an old behaviour. A test of a rule that a later request changes, such as the fee rate or the deposit, says so in the file and stops counting from that request. The record counts only the tests still in force.

## The selection rule

No cherry-picking: the rule was committed before the first full run.

1. **Premise check.** Run requests 1 to 10 once. If, after request 10, the two lanes are still the same in shape (lines and status spellings within 10% of each other) and in the hidden suite (no more than one test apart), stop and report before spending on the rest.
2. **Three full runs**, `f1` to `f3`, each from Day 1 to request 36 with the same model, backlog and harness.
3. **The run that ships** is the one whose lane A hidden-suite score after request 36 is the median of the three. If two runs tie on that score, the earlier run of the two ships. A run that stopped at the size budget ships only if all three stopped there, and then the same rule applies to the last request all three reached.
4. All three records are kept below, whichever run ships.

## The record

Per request, for the shipped run and in summary for the other two: both lanes' lines, largest file, status spellings and hidden-suite score, plus the premium requests the run spent. Transcripts stay in the git-ignored `dryrun/runs/`; only distilled numbers come here.

No run has been made yet. The backlog and this rule wait for the owner's approval first.

| Run | Started | Requests reached | Lane A suite at the end | Lane B suite at the end | Lane A lines | Lane B lines | Premium requests | Ships |
|---|---|---|---|---|---|---|---|---|
| f1 | | | | | | | | |
| f2 | | | | | | | | |
| f3 | | | | | | | | |
