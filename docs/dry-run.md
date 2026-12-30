# Dry run

Before anyone runs the workshop, agents run it end to end on the GitHub Copilot CLI, on the same light model in both workshop lanes. The first question was whether lane A degrades while lane B holds; at the workshop's sizes the runs do not show it. What they do show is [what asking caught, and what it cost](#what-asking-caught-and-what-it-cost), and that is the workshop's message. The harness is `src/workshop/dryrun/`. It is facilitator tooling that participants never run.

## The model

| Fact | Value |
|---|---|
| Model | MAI Code 2 Flash |
| Copilot CLI id | `mai-code-2-flash` |
| CLI version | 1.0.124 |
| Probe date | 2026-12-10 |
| Multiplier | 1 premium request per model call (the probe's usage file: 1 request, cost 1) |

The CLI rejects an unknown id with `Model "<id>" is not available.` and does not list the valid ones. `mai-code-flash-2` and `microsoft-ai-code-flash-2` were rejected this way. The working id is the one the CLI's own model picker stores.

Each call's usage file gives the session's totals so far, not that call's alone: requests, premium requests and AI credits (`totalNanoAiu`, 10⁹ to a credit). On an account billed in AI credits the premium-request figure is still reported, and the budget guard counts it.

## Running it

From the clone, with the vault passwords file in place ([facilitator guide](facilitator-guide.md#vault)) and the CLI signed in:

```powershell
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --steps 1-2
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --resume-run <name> --steps 1-3
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --day180 --run <name>
```

| Option | Meaning |
|---|---|
| `--steps 1-2` | The steps to run, as a range or one step, within Day 1's steps 1 to 3: the dry run opens a Day 1 round in a temporary folder. A new run starts at step 1, because every step builds on the ones before it. The results below ran steps 1-7 in one pair of lanes, before the day had rounds. |
| `--run <name>` | The new run's name. The default is the date and time. |
| `--resume-run <name>` | Continue a run that was killed, or extend one to more steps. Finished phases are skipped. A phase that was cut off is redone from that lane's commit at its start. |
| `--budget 200` | Refuse to start when the estimate is over this many premium requests. |
| `--model` | The CLI model id. The default is the pinned one above. A resumed run keeps the model it started with. |
| `--timeout 30` | Minutes one agent call may take. A call that runs over is stopped and recorded as `timed_out`, and the step is judged as it stands. |
| `--backlog 1-10` | After Day 1, the aging factory's backlog requests: [aging](aging.md#running-the-factory). |
| `--answers asked` | How lane B's questions are answered in a new run: `asked`, only the card lines that answer them, or `card`, the whole card, an upper bound. The default is `asked` with `--backlog` and `card` without it. |
| `--size-budget 4000` | With `--backlog`, stop when a lane's app passes this many lines. |
| `--day180` | Run Day 180's steps, 4 to 7 or the `--steps` given, on the sealed round: [one Day 180 step](#what-one-day-180-step-does). |
| `--checkpoint 54` | With `--day180`, run on the apps frozen after that request instead of the shipped round: [checkpoints](aging.md#checkpoints). |

Before it starts, the run prints its estimate: steps × 2 lanes × about 5 calls × the multiplier. Without the passwords file it stops before spending anything and reports `not confirmed`.

## What one step does

1. **Lane A.** It sends `prompt-a.es.md` with `--yolo --autopilot`. Step 1 opens the run's session with `--session-id <fixed id>`, and every later step sends `--resume <same id>`: one chat for the day, as in the room.
2. **Lane B.** It copies the rung in (`rung N`) and commits it. Then it opens a new session with `prompt-b.es.md`, `--yolo` and `--no-ask-user`, so the question round comes back as text instead of a form nobody can answer. Then it replies with `--resume` to that session, as the person in the room would. If the agent's last message asks a question, the reply is the step's `answer-card.es.md`, read off the card. If it asks nothing, the reply is `Adelante, construye.` Then lane B builds. `run.json` records whether it asked.
3. **After both lanes.** It saves each lane's diff since the start of the step (lane B's since its rung) and commits it in the lane. Then it runs `judge N` with the step's password, never touching the clipboard.

A call that exits non-zero with a network error, on stderr (`Failed to load models`) or in a `session.error` event (a sign-in timeout that cut the session short), lost the model. It is tried once more as `<name>.retry`, resuming the session if the failed call had opened it. The failed attempt is kept in the call's `retry_of`, with the error line. A call the CLI refused before it started, with no session and no network error, stops the run instead of being recorded as a finished step; the prompt goes as one `--prompt=` argument, so a reply that starts with a card line is never read as a flag.

Every call also passes `--output-format json`, which keeps the event stream and the session id the CLI reports, plus `--share <transcript>` and `--usage-output-file <file>`. The issue's `-s` is not used: the JSON stream replaces it. Lane A's usage for a step is the session total minus the total after the step before. Lane B's is its session's total. A figure the CLI does not report is recorded as `unknown`, never 0.

## What one Day 180 step does

The run opens the sealed round once, with the `DAY180` password, as `scripts\open.bat day180` does, and records each lane's commit tagged `day-180`. Then, for each step:

1. **Each lane goes back to the aged commit** right before its own turn, as the room's `scripts\reset.bat` does, and `run.json` records that it stands there with nothing else in it (`from_aged`). While one lane's agent works, the other lane's folder is moved into the run's `-keep` folder, because an agent may look above its own folder and work on whatever app it finds.
2. **Lane A** gets `prompt-a.es.md` in a new session with `--yolo --autopilot`: a new chat per step, as in the room.
3. **Lane B** gets `prompt-b.es.md` in a new session, then the person's reply to its question round, read off the step's answer card as on Day 1. It gets no rung: it climbed them all in the factory.
4. **The judge** runs `judge N`. `run.json` keeps each lane's maintenance figures beside the score line: the step's own checks, the places still holding the old rule, the old rule found elsewhere, the extra files and the regressions by name.

## Where things go

- **Lanes:** created by `setup` with no windows, in the system temp folder under `two-lanes-dryrun/<run>/`. That is outside the clone, as in the room. The judge's typed passwords and `results.jsonl` sit beside them. A step's password is stored only just before that step is judged.
- **The CLI's profile:** `copilot-profile/` beside the lanes is the CLI's home for the run. The facilitator's own skills, instructions and session history therefore stay out of both lanes, which see only what a participant's fresh install sees. Sign-in is held by the operating system, so it still works. The lanes' `.venv` is first on the PATH, as the VS Code lane settings make it.
- **Records:** `dryrun/runs/<run>/`, which git ignores:
  - `run.json`: every number per step and lane. That covers the session id sent and reported, whether lane A resumed and stayed in one session, whether lane B's session was new, wall-clock seconds, exit codes, timeouts, usage, the diff file and the judge's score line, summary and pass counts, with the open-rule tests counted apart (`open_passed` of `open_tests`). It is saved after every phase.
  - `a-0N.md`, `b-0N.questions.md`, `b-0N.md`: the transcripts.
  - `*.events.jsonl` and `*.stderr.txt`: what each call printed.
  - `*.usage.json`: what each call reported spending.
  - `a-0N.diff` and `b-0N.diff`: each lane's diff.
  - `judge-0N.json`: the judge's full record.

## Results: three runs, steps 1-7

These runs predate the question round at every step; the current results are [the question round at every step](#results-the-question-round-at-every-step-steps-1-7). Three complete runs (`r1`, `r2`, `r3`), each with its `run.json`, on CLI 1.0.124 and `mai-code-2-flash`, with the steps, rungs and judge packs as they stand on `main`. `r1` ran steps 1-4 first as the premise check, then continued to step 7.

### The verdict: the premise does not hold

**Lane A never scores below lane B.** At every step of every run, lane A passes as many contract tests as lane B, or more. The premise was that lane A degrades by step 4-6 and lane B does not, in at least 2 of 3 runs. That happens in none.

### Score curve

Tests passed per run (`r1`, `r2`, `r3`), then the median.

| Step | Tests | Lane A | Median A | Lane B | Median B |
|---|---|---|---|---|---|
| 1 | 9 | 9, 9, 9 | 9 | 9, 9, 9 | 9 |
| 2 | 16 | 15, 14, 16 | 15 | 15, 14, 14 | 14 |
| 3 | 22 | 21, 20, 22 | 21 | 20, 20, 20 | 20 |
| 4 | 29 | 28, 27, 29 | 28 | 27, 26, 27 | 27 |
| 5 | 36 | 35, 34, 36 | 35 | 34, 32, 34 | 34 |
| 6 | 44 | 41, 35, 42 | 41 | 39, 33, 39 | 39 |
| 7 | 48 | 45, 37, 45 | 45 | 43, 36, 43 | 43 |

The spread is narrow: a lane's score moves by at most 2 tests across runs, except in `r2` from step 6. There, lane A's step 6 call failed on the network after 13 seconds (exit 1) and did no work, and lane A still finished level with lane B.

### Where lane A breaks

It doesn't break; it loses the same tests lane B loses. Every failure in either lane is a rule the change request leaves to a question: a contract "Settled" answer, or one of step 6's timing rules.

- Steps 2-5: reserving a tool you hold (201 instead of 409), and joining the queue of a `reserved` tool (409 instead of 201).
- Step 6: the clock jumping past two reservations, plus-before-basic order around a ready reservation, and a ready reservation through a repair.
- Old behaviour almost never breaks. Across both lanes and all three runs, one test that passed at a step failed at a later one: in `r3`, lane A's step 7 fix broke step 6's "a ready reservation keeps its place". Step 6, the cumulative change meant to snowball lane A, broke nothing from steps 2-4 in either lane.
- Status spellings: one per status in both lanes, at every step of every run. Lane A never invented `borrowed`, `broken` or another synonym.
- The page agrees with the API in both lanes. Lane A's `r1` page from step 4 has one tool whose status the judge could not read (`page unknown`), which is not a disagreement.

### Lane B's question rounds

- Lane B asked a question round only at step 2, the grill rung: 4, 6 and 7 numbered questions, in one round each time. At every other step it read the repo and built at once. The instruction "if anything is ambiguous, ask ONE round" did not trigger questions without the grill.
- The step 2 round was harmful. All three runs recommended "only an `on_loan` tool can be reserved", against the contract (`on_loan` or `reserved`). The harness's "acepto tus recomendaciones" accepted it, so lane B failed "joining the queue of a reserved tool" from step 2 to the end, every time. Lane A got it right in 2 runs of 3.
- In the room a person answers those questions, so the round helps only if the person knows the answer, or asks. The CLI run cannot show that; it is the first thing the VS Code rehearsal should watch.

### Agent time against the 7-minute budget

Wall-clock per lane per step, in minutes (`r1`, `r2`, `r3`). Every step fits; the longest is lane B's step 6 at 6.2 minutes.

| Step | Lane A | Lane B |
|---|---|---|
| 1 | 2.3, 1.4, 2.3 | 2.7, 1.7, 2.9 |
| 2 | 2.1, 2.0, 1.5 | 1.8, 2.2, 3.8 |
| 3 | 1.5, 1.5, 2.2 | 1.5, 3.2, 1.7 |
| 4 | 1.7, 1.5, 1.5 | 2.6, 3.2, 3.0 |
| 5 | 2.2, 1.8, 1.5 | 2.0, 2.7, 2.5 |
| 6 | 2.8, 0.2 (network failure), 2.7 | 2.1, 6.2, 5.1 |
| 7 | 2.5, 1.8, 1.4 | 1.8, 3.1, 4.0 |

### Rescue

Lane B never needed a rescue. Its app started at every step of every run, and from step 3 it ran `gate.bat`, fixed any red and ended every step on `GATE PASS`. A rescue would not have helped anyway: lane B's failures are rules it built the way it understood them, and its own tests encode that understanding.

### Shape: largest file and total lines

Lines of code and the largest file, in lines, per run.

| Step | Lane A total | Lane A largest | Lane B total | Lane B largest |
|---|---|---|---|---|
| 1 | 207, 190, 204 | 122, 120, 123 | 184, 186, 195 | 113, 120, 126 |
| 2 | 280, 281, 282 | 163, 178, 184 | 267, 271, 278 | 160, 178, 170 |
| 3 | 337, 341, 341 | 220, 238, 243 | 322, 328, 361 | 215, 235, 250 |
| 4 | 402, 407, 419 | 259, 275, 286 | 411, 431, 506 | 304, 338, 352 |
| 5 | 458, 466, 477 | 299, 318, 330 | 569, 599, 671 | 346, 389, 400 |
| 6 | 518, 466, 546 | 359, 318, 399 | 618, 692, 760 | 395, 373, 395 |
| 7 | 535, 487, 557 | 376, 337, 410 | 620, 707, 765 | 395, 388, 400 |

Lane B writes more code: tests, the state machine module, specs. Its largest file grows to the ratchet's 400-line cap and stops there. Lane A's largest file is no bigger. At this app's size, one file of about 400 lines is not yet a mess a light model loses its way in.

### Credits against the estimate

| | Estimate | Spent |
|---|---|---|
| Premium requests, 3 runs | 210 (7 steps × 2 lanes × 5 calls × 3) | 62 |
| AI credits, 3 runs | 1,500 budget | 29.4 (9.2, 9.7, 10.5) |

The CLI counts one premium request per prompt sent, not per model call: a lane A step is 1, a lane B step 2 (questions, then the reply). Each prompt makes about 15-20 model calls. The estimate's "5 calls" should read "2 prompts" for lane B and "1" for lane A.

### The CLI is not VS Code

- The CLI agent runs one prompt to completion with no person watching. Lane A gets no "fix it" follow-ups, and lane B's questions are answered by a fixed reply.
- `--no-ask-user` turns lane B's questions into text, so a round that VS Code would show as a form comes back as prose; whether VS Code's agent asks more often is not confirmed.
- VS Code's autopilot and context handling may compact a day-long chat differently. Lane A's single session here stayed coherent across seven prompts.

### Recommended changes

The steps stay as they are until the owner decides which of these to take; that go/no-go lives in the umbrella issue's decision log.

1. **Stop stating the contract in full in the change request.** Today each request lists every endpoint, status code and rule, so a light model one-shots it in both lanes. Keep the endpoints and the field names, which the judge needs, and move the rules to the short slide paragraph. Lane A then has to guess, and lane B has its question round and spec to get them right.
2. **Make a step cut across the earlier ones before step 6.** Step 6 is the only change that rewrites old rules, and both lanes absorb it. Candidates: the waitlist order by tier at step 4, or the reservation expiry at step 5.
3. **Answer lane B's questions like a person, not "I accept".** In the dry run, have the harness answer from the contract's "Settled" lines, as a participant reading the step slide would. The rungs stay the same, and the answer is what the room gives. In the room, put the settled answers on the step slide's back or in a facilitator card, so lane B's questions have someone who can answer them.
4. **Make the question round happen at every step.** Lane B's instruction file says to ask when something is ambiguous, and the model decides nothing is. Rung 2's grill could become "every change request starts with the question round", which is how lane B works from step 2 in the plan.
5. **Retry a call that fails on the network.** `r2` lost lane A's step 6 to a network error that the harness recorded as a finished step.
6. **Timing stays.** Every step fits in 7 minutes with room to spare, so no step needs trimming. The minute-10 hard stop is safe.

## Recalibration check: shorter change requests, steps 1-4

Recommendations 1, 3 and 5 were tested in one run, `s1`, on steps 1-4, with the same CLI and model. Recommendation 1: each change request kept its opening paragraph, the endpoints, their fields and the status words, and dropped its rule list. Recommendation 3: lane B's questions were answered from the step's answer card. Recommendation 5: the network retry.

### The verdict: lane B still does not beat lane A

| Step | Tests | Lane A | Lane B | Lane B asked | Minutes A | Minutes B |
|---|---|---|---|---|---|---|
| 1 | 9 | 5 | 5 | no | 1.0 | 1.5 |
| 2 | 16 | 6 | 6 | yes, 5 questions, answered from the card | 2.6 | 2.2 |
| 3 | 22 | 8 | 8 | no | 1.3 | 2.5 |
| 4 | 29 | 11 | 11 | no | 1.4 | 5.9 |

Both lanes fail exactly the same tests at every step, and for one reason: `POST /api/loans` answers 200 instead of 201. Without the request saying "201", both agents kept FastAPI's default. Every judge test that makes a loan checks that code first, so this one miss hides 18 of the 29 tests at step 4, in both lanes alike. The rules the change was meant to expose are never reached.

- Both lanes guessed the 404 and 409 answers right without being told.
- Lane B asked only at step 2, the grill rung, as before; a shorter request did not make it ask at steps 1, 3 or 4. So the answer card was used once, and step 1's status code, where the miss starts, was never a question.
- Lane B cost more: about 3.0 AI credits against lane A's 2.0, 8 premium requests against 4, and 5.9 minutes at step 4, still inside the 7-minute budget.
- No call failed on the network, so the retry did not fire.

The shorter requests are therefore not on `main`; the steps keep their full requests. The answer cards and the harness's card reply are kept: the cards carry the "Settled" answers that no request states, which is recommendation 3 on its own.

### The next lever

Treat the success codes as part of what the request must name, like the endpoints and the fields: "`POST /api/loans` … responde 201 con `{loan_id}`". Then drop only the rules, rerun steps 1-4, and see whether the hidden tests split the lanes. Changing the judge so a test's set-up accepts any 2xx would do the same from the other side, but it changes what the judge measures, so it is the owner's call. Neither has been run.

## Results: the question round at every step, steps 1-7

The current steps: full change requests with their success codes, lane B's questions answered from the step's answer card, and lane B's prompt opening every step from 2 with the grill rung: one round of questions with a recommended answer each, then a spec, then the build. Three complete runs (`w1`, `w2`, `w3`), same CLI, model and judge as above.

### The verdict: lane B leads at every step from 2, in all three runs

Tests passed per run (`w1`, `w2`, `w3`), and the sum over the seven steps.

| Step | Tests | Lane A | Lane B |
|---|---|---|---|
| 1 | 9 | 9, 9, 9 | 9, 9, 9 |
| 2 | 16 | 14, 15, 14 | 16, 16, 16 |
| 3 | 22 | 20, 20, 20 | 22, 22, 22 |
| 4 | 29 | 27, 27, 27 | 29, 29, 29 |
| 5 | 36 | 34, 34, 34 | 36, 36, 36 |
| 6 | 44 | 38, 38, 39 | 44, 44, 42 |
| 7 | 48 | 42, 43, 43 | 48, 47, 46 |
| Sum | 204 | 184, 186, 186 | 204, 203, 200 |

Neither lane fails anything the change request states. Every test lane A loses is a rule the request leaves to a question, and lane A guesses it silently.

### Which steps decide it

- **Step 2: reservations.** Lane A gets "reserving an `available` tool is refused" wrong in all three runs, and "joining the queue of a `reserved` tool" in two; it never revisits either. Lane B's own recommended answer was the same wrong rule ("only an `on_loan` tool can be reserved"); the card corrected it before any code existed.
- **Step 6: the rules change.** Lane A loses 3 or 4 timing rules: two reservations expiring in one clock jump, a ready reservation keeping its place, no time running during repair, and reserving again after expiry. Lane B asked at step 6 in `w1` and `w2` and passed every one. In `w3` it built without asking, and it lost the same two timing rules as lane A. That run is the control inside the experiment: without the question, lane B guesses as lane A does.
- **Steps 3, 4, 5 and 7** add no gap on their own. Lane B asked at step 3 in every run and passed "fees after a return", which it missed in one earlier run that did not ask.
- **Regressions, one per lane, both in `w2`:** lane A's step 3 broke "joining the queue of a `reserved` tool", which it had passed at step 2, and lane B's step 7 fix broke one step-6 expiry test it had passed.

### Questions, time and spend

- Lane B asked at steps 2, 3, 5 and 7 in every run, at step 4 in one run of three and at step 6 in two of three. It never asked at step 1, whose prompt carries no grill line.
- Two lane B calls (`w1` step 4's question round, `w2` step 6's build) ended with exit code 1 after finishing their work. The CLI logged no error event with it, so the cause is unknown. They were not network errors, so the retry did not fire, and each lane was judged as it stood.
- Wall-clock per lane per step, in minutes (`w1`, `w2`, `w3`). The question round costs lane B time: one lane-step ran over the 7-minute budget.

| Step | Lane A | Lane B |
|---|---|---|
| 1 | 1.5, 1.1, 2.2 | 1.9, 1.6, 1.7 |
| 2 | 1.4, 1.3, 1.4 | 2.0, 1.9, 1.8 |
| 3 | 1.6, 1.5, 1.6 | 2.0, 2.2, 2.7 |
| 4 | 1.5, 1.2, 1.6 | 3.0, 3.1, 2.8 |
| 5 | 1.1, 1.3, 2.2 | 2.9, 2.4, 2.5 |
| 6 | 1.8, 2.3, 2.5 | 3.3, 2.3, 4.1 |
| 7 | 1.9, 1.1, 1.3 | 4.4, **7.3**, 5.0 |

- Spend per run: lane A 4.5, 3.9 and 4.5 AI credits and 7 premium requests; lane B 6.4, 7.6 and 7.0 credits and 14 requests. The three runs cost 33.9 credits and 63 requests in all.

### What the room should take from it

A change request always leaves rules in someone's head. Structure does not make the model guess better: lane B's own first guess was often the wrong one. What it does is turn the guess into a visible question that a person who knows can correct before any code exists. The answer only helps if that person gives it, which is what the answer cards are for.

## Results: open rules counted apart, and a shorter grill, steps 1-7

Two changes, then one complete run (`v1`), with the same CLI, model and change requests as `w1`-`w3`:

- **The judge counts open rules apart.** The 13 judge tests that rest on a contract "Settled" answer are marked as [open rules](judge.md#the-summary): 3 at step 2, 1 at step 3, 2 at step 4, 3 at step 5 and 4 at step 6. From step 2 the summary opens with two counts per lane, for example `Rules the request states: A 13/13, B 13/13. Rules it leaves to a question: A 2/3, B 3/3.` The tests themselves and the score line are unchanged.
- **A shorter grill.** Lane B asks at most 3 questions, the riskiest open rule first, and only about what the request leaves open. When nothing is open, it says so in one line. The spec keeps its goal and acceptance checks and drops "out of scope". Lane A's prompt is unchanged.

### The verdict: every test lane A loses is an open rule

| Step | Stated rules | Open rules | Lane A stated | Lane B stated | Lane A open | Lane B open |
|---|---|---|---|---|---|---|
| 1 | 9 | 0 | 9 | 9 | — | — |
| 2 | 13 | 3 | 13 | 13 | 2 | 3 |
| 3 | 18 | 4 | 18 | 18 | 3 | 4 |
| 4 | 23 | 6 | 23 | 23 | 5 | 6 |
| 5 | 27 | 9 | 27 | 27 | 8 | 9 |
| 6 | 31 | 13 | 31 | 31 | 9 | 13 |
| 7 | 35 | 13 | 35 | 35 | 9 | 13 |

Over the seven steps lane A scored 192 and lane B 204, out of 204. Both lanes passed every rule the request states, at every step. Lane A lost 4 open rules and lane B none. The split now shows in the judge's own first line, so nobody has to read the failing tests to see where the gap is.

### Which steps decide it

- **Step 2.** Lane A guessed that a member cannot join the queue of a `reserved` tool, and carried that through step 7. Lane B's third question recommended the same wrong rule. The card corrected it before any code existed.
- **Step 6.** Lane A lost three timing rules: two reservations expiring in one clock jump, a ready reservation keeping its place, and reserving again after expiry. Lane B's first question was the second of these, with the right recommended answer, and it passed all 13 open rules.
- **Step 5.** Lane B said in one line that nothing was open, got "go ahead" with no card, and passed all 3 of the step's open rules. Lane A guessed them right too. When the request already makes the answer obvious, the question round costs one short call and nothing else.

One run is not a spread. Lane A scored a little higher here than in `w1`-`w3` (192 against 184-186), because it guessed "reserving an `available` tool is refused" right this time. The steps that decide the gap are the same.

### Time and spend

| Step | Lane A min | Lane B min | Lane B questions |
|---|---|---|---|
| 1 | 1.3 | 1.9 | no grill at step 1 |
| 2 | 1.7 | 2.7 | 3 |
| 3 | 0.9 | 1.9 | 3 |
| 4 | 1.6 | 2.2 | 3 |
| 5 | 0.8 | 1.8 | none open |
| 6 | 1.9 | 4.7 | 3 |
| 7 | 1.2 | 2.4 | 3 |

- **Faster.** Every lane-step fits the 7-minute budget. Lane B's longest step is 4.7 minutes, against 7.3 in `w2`, and its step 7 took 2.4 minutes, against 4.4-7.3 before. Its seven steps took 17.6 minutes in all, against 19.5-20.8. From step 2 each question round took 22-35 seconds. Every call exited 0, and no network retry fired.
- **Not cheaper.** Lane A spent 4.0 AI credits and 7 premium requests, and lane B 7.5 credits and 14 requests, the same as `w1`-`w3` (6.4-7.6 credits). Lane B still makes two calls a step, and the building, not the questions, is most of what it spends. Its costliest step was step 6, at 2.1 credits.

### What the room should take from it

The judge now says it in one line: both lanes did everything the request asked, and the difference is entirely in what the request left open. Lane A filled those gaps silently. Lane B asked at most 3 questions, a person corrected the wrong guesses from the card, and it lost nothing.

## Independent re-check: a fairness review and one more run, steps 1-7

A separate session, on a different model and with no part in the runs above, read the judge, the 13 open-rule tests, the seven change requests, the answer cards, both lanes' prompts and lane B's rungs. It then ran steps 1-7 once more (`x1`) with the same harness, CLI and model as `v1`, and changed nothing.

### The verdict: confirmed, with caveats

**What holds.** Both lanes pass every rule the request states, at every step, and every test either lane loses is an open rule. Lane B is never behind lane A. Every lane-step fits the 7-minute budget.

**What does not hold as reported.** The size of the gap, and "lane B loses nothing". `v1` gave lane A 192 and lane B 204 out of 204. `x1` gives 196 and 200, and at step 7 the lanes are one test apart: 45 against 46 of 48. Which rules lane A loses also changed. The gap depends on two things that vary from run to run: whether lane B runs its question round at step 6, and how lane A happens to guess one step-2 rule.

### The run

| Step | Stated rules | Open rules | Lane A stated | Lane B stated | Lane A open | Lane B open | Lane B's question round | Lane A min | Lane B min |
|---|---|---|---|---|---|---|---|---|---|
| 1 | 9 | 0 | 9 | 9 | — | — | no grill at step 1 | 1.7 | 1.5 |
| 2 | 13 | 3 | 13 | 13 | 3 | 3 | 3 questions | 1.3 | 1.7 |
| 3 | 18 | 4 | 18 | 18 | 4 | 4 | 3 questions | 1.0 | 1.6 |
| 4 | 23 | 6 | 23 | 23 | 5 | 6 | none: it built at once | 1.1 | 2.0 |
| 5 | 27 | 9 | 27 | 27 | 8 | 9 | 1 question | 0.9 | 1.7 |
| 6 | 31 | 13 | 31 | 31 | 10 | 11 | none: it built at once | 1.5 | 3.2 |
| 7 | 35 | 13 | 35 | 35 | 10 | 11 | none open | 0.9 | 2.6 |

- **Step 2 did not split the lanes.** Lane A let a member join the queue of a `reserved` tool, the rule it got wrong in `w1`-`w3` and `v1`. Lane B's first question recommended the wrong rule again, and the card corrected it. Both lanes scored 16 of 16.
- **Step 4.** Lane A answers 422 to a return whose body is `{}`. Lane B passed, but it had asked nothing at this step: it refactored and built in its first call. Both lanes guessed, and lane B guessed right. This one test is the whole of lane B's lead in `x1`.
- **Step 6.** Lane B again built in its first call, so it got no card, and it lost the same two open rules as lane A: two reservations expiring in one clock jump, and a ready reservation keeping its place.
- **Time and spend.** Lane B's longest step is 3.2 minutes, and its seven steps took 14.2 minutes, against lane A's 8.3. Lane A spent 4.2 AI credits and 7 premium requests, lane B 5.7 and 14. Every call exited 0, and no retry fired.

Over the five runs with the question round at every step (`w1`-`w3`, `v1`, `x1`), lane A passed 42 to 45 of the 48 tests at step 7 and lane B 46 to 48. Lane B led every time, by 6, 4, 3, 4 and 1 tests.

### What decides the gap

- **Whether lane B asks at step 6.** It asked in three of the five runs and passed all four of the step's open rules each time. In the other two (`w3`, `x1`) it built without asking and lost the same two rules both times. The lesson holds in both directions; "lane B loses nothing" does not.
- **One step-2 guess.** In `v1`, 10 of the 12 points between the lanes trace to one rule, "only an `on_loan` tool can be reserved". The sum over the steps counts a lost test again at every later step, and two step-6 tests cannot reach their own rule without that one. `v1`'s four lost tests show two wrong rules, not four. In `x1` lane A guessed that rule the other way, and most of the gap went with it.

### Is it fair?

- **Nothing is rigged against lane A.** Its prompt is the change request, byte for byte. Both lanes start from the same starter, on the same model, and the judge treats them alike. No lane read a judge pack or a card: no transcript of `v1` or `x1` names one. Lane B's rungs carry no "Settled" answer. Lane A never ended a step with a question, so nothing it asked went unanswered.
- **Ten of the 13 open rules are open, and a careful developer would ask about them.** Examples: what "409 if the rules do not allow it" covers, whether a new `plus` member overtakes a ready reservation, and whether a deposit is released on a damaged return. No test contradicts its request.
- **Three of the 13 are answered by the request itself.** "The deposit on a tool over €100" checks only what the step-5 request says. "The waitlist after a return" follows from "borrowing it takes them off the waitlist". "The waitlist through a repair" follows from "`reserved` when the waitlist is not empty". No lane failed any of them in five runs. They add three to both lanes' open counts, and so favour neither.
- **One request leans the wrong way.** Step 2 opens with "if a tool is on loan, a member can reserve it". Read as "only if", that is the wrong answer to "joining the queue of a `reserved` tool". Lane B recommended the wrong rule in `v1` and in `x1`, and lane A built it in four runs of five. Real requests are worded like this, so the rule is realistic. It is also the rule most of `v1`'s gap rests on.
- **Two step-6 tests do not measure their own rule in a lane that got step 2 wrong.** "A plus member reserving a tool that is ready for a basic one" and "Reserving again after a reservation expired" both start by reserving a `reserved` tool. In `w1`-`w3` and `v1` lane A failed both with "the reservation answers 409 instead of 201", which is the step-2 rule. So `v1`'s "three timing rules at step 6" are one timing rule, plus the step-2 rule met twice more. Lane A's `v1` code would have passed the second of those tests had it been reached.
- **The dry run's reply is more generous than the room's.** When lane B asks anything, the harness sends the whole card. The [facilitator guide](facilitator-guide.md#the-step-loop) tells a person to answer only what was asked. At step 6 of `v1` lane B asked about one of the step's four open rules, plus two things the judge does not test, and received all of the card's answers. Its 13 of 13 is therefore the most a room can get, not what a room that follows the guide would get. No run has measured that case.
- **Only lane B can be given the answers.** The open count measures what lane A was never told, so on those tests lane A passes only when it guesses right. That is the workshop's design, not a flaw in the judge, and the earlier runs are the control: with a fixed "I accept" in place of the card, lane B did no better than lane A. The honest reading stays the one [above](#what-the-room-should-take-from-it): the question helps only when a person who knows answers it.

### Would a participant understand the summary alone?

Mostly. `Rules the request states: A 35/35, B 35/35. Rules it leaves to a question: A 10/13, B 11/13.` reads correctly on its own, and the sentences under it name what failed in plain words. Three things it cannot tell a reader:

- **The counts are tests, and they are cumulative.** A rule lost at step 2 comes back in every later step's count.
- **A sentence can name a rule the lane never reached.** In `v1`, "A plus member reserving a tool that is ready for a basic one: the reservation answers 409 instead of 201" reads as a tier-order mistake. It is the step-2 refusal.
- **It does not know whether lane B asked.** In `x1` lane B's 11 of 13 looks like a lane that asked and still got it wrong. It never asked at that step.

### Fixes worth considering

None is applied. Each one changes a test, a prompt or the reveal, so each is the owner's call.

1. **Quote the tests lost at step 7, with the spread over the runs, not the sum over the steps.** "Lane A 3 to 6 tests short, lane B 0 to 2" is what a table of participants will see. "192 against 204" counts one guess up to six times.
2. **Let "Reserving again after a reservation expired" reach its own rule.** If the next member borrows the tool before the first reserves again, the tool is `on_loan`, and the test no longer depends on step 2. "A plus member reserving a tool that is ready" cannot avoid a `reserved` tool, so its first assertion should say that the queue was refused, not leave the order unread.
3. **Take the marker off the three tests the request answers,** or say "ten open rules" at the reveal.
4. **Make the dry run and the room answer the same way.** Either the room reads the whole card when lane B asks, as the harness does, or the reported lane B score is labelled as the upper bound. Which of the two the workshop teaches is a product choice.
5. **Decide whether lane B's question round should be this easy to skip.** Step 7's prompt says to wait for the answers before touching the code. Steps 2 to 6 do not, and steps 4 and 6, where lane B built at once in `x1`, put a second instruction between the grill line and the request. The same explicit stop at every step would make the rung do what it says. It is also a change to lane B's prompt, which the calibration rule says not to tune for a win.
6. **At the debrief, ask "did your lane B ask at this step?" before reading the rules line.** The answer explains a lane B that lost an open rule.

## Results: Day 180, three runs on the sealed round

Three runs, `d1` to `d3`, each worked steps 4 to 7 once in both lanes on the sealed round, `f2`'s aged apps ([aging](aging.md#the-day-180-round)), with `mai-code-2-flash` on Copilot CLI 1.0.128 and lane B's questions answered from the card lines it asked about. They ran at the same time, each in its own folder. Every step started from the aged commit in both lanes, as `run.json` records for each one.

The page check first read lane A's page as `unknown`: its row for a tool on loan holds a "Damaged" checkbox, and the judge took the box's label for a second status. A label names a form field, as a button does, so the judge now skips labels as it skips buttons. Every step was then judged again from the commit the harness had saved, and the figures below are from that second judging. Only the page part changed: lane A's page reads ✓ at every step, as lane B's did. Step 5 was judged a third time after one place in lane B's record was corrected: its pattern for the function that derives a status stopped at the function's signature, so it read the place as unchanged whatever the body held.

### The verdict: on `f2`'s apps, structure does not pay at change time

No lane broke an old behaviour at any step of any run, so the question the room predicts, which lane breaks fewer old behaviours, comes out level at every step. On the step's own checks lane A matched or beat lane B in all twelve pairs. Lane B took two to three times as long, and spent twice the premium requests.

| Step | Lane | Own checks, d1 / d2 / d3 | Places changed, d1 / d2 / d3 | Regressions | Extra app files, d1 / d2 / d3 | Agent time, s, d1 / d2 / d3 |
|---|---|---|---|---|---|---|
| 4 period | A | 8/8, 8/8, 8/8 | 2/2, 2/2, 2/2 | none | 0, 0, 0 | 92, 77, 65 |
| 4 period | B | 7/8, 7/8, 7/8 | 4/4, 4/4, 3/4 | none | 1, 1, 1 | 229, 267, 257 |
| 5 lost | A | 13/13, 12/13, 12/13 | 3/3, 2/3, 2/3 | none | 1, 1, 1 | 84, 75, 70 |
| 5 lost | B | 12/13, 13/13, 11/13 | 3/4, 4/4, 3/4 | none | 3, 3, 3 | 154, 205, 251 |
| 6 member page | A | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | none | 0, 0, 0 | 38, 65, 49 |
| 6 member page | B | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | none | 0, 0, 0 | 90, 63, 85 |
| 7 inventory | A | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | none | 1, 1, 1 | 36, 38, 51 |
| 7 inventory | B | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | none | 1, 1, 1 | 93, 110, 96 |

Each lane's hidden suite stayed at the 108 of 116 it passed at the freeze, less the tests a step's rule replaces. The score line's totals therefore move only with the step's own checks. Agent time includes lane B's question round. The longest call was lane B's step 4 in `d2`, 4.4 minutes, inside the room's 7-minute stop.

### What each step showed

- **Step 4, the supporter's period.** Lane A has the 7-day period in two places, both in `app/main.py`, and changed both in every run. Lane B has it in four: two of them are fallbacks for a loan with no stored due date, one in `app/reports.py`. It changed all four in two runs and left the report's own copy at 7 in `d3`, a stale copy no test reaches. Lane B failed the supporter's renewal in all three runs. Its aged app counts a renewal from the clock rather than from the due date, a change it made to fix request 19's field bug, so a renewal on day 2 falls due on day 16, not day 29. The bug was in lane B before the step, and the step's test is the first to show it.
- **Step 5, a lost tool.** Both lanes made the endpoint, ended the loan, charged the value and emptied the waitlist. The misses are on the card's rules: a lost tool that can still be edited (lane A in `d2` and `d3`, lane B in `d1` and `d3`), and late fees that kept running (lane B in `d3`, which asked nothing that run). Lane B put the new status in its type, its set of statuses and the one function that derives a status in every run. Each lane's only missed place is the edit guard, in the runs where its edit test fails. Lane A has three places for the status set and lane B four, and lane B added three app files each time, a module of its own for the new endpoint among them.
- **Step 6, the field bug.** Both lanes fixed the member page in every run, in the same two places, with no extra file. Lane B asked in two runs of three. Whether it wrote a failing test first, as rung 7 says, is in its diffs but not in the judge.
- **Step 7, the inventory export.** Both lanes pass all eight checks in every run, open rules included. Lane A added the endpoint to `app/main.py`, lane B to `app/reports.py`. A tie, every time.

### Spend

The three runs spent 36 premium requests: 1 per step in lane A and 2 in lane B, with no retries. With `f2` and `f3`, 117 each ([aging](aging.md#the-record)), this round of work spent 270.

### What the room should take from it

On these apps the thesis does not show at change time, in tests or in regressions. Both aged apps are under 1,600 lines, and this model holds lane A's 756-line `app/main.py` in view. What differs is that lane B's history carries a regression of its own from the factory, which step 4 shows. The rungs cost lane B time and requests on every step, and lane B's lessons line kept a wrong rule. A room that predicts "lane B breaks less" will see a tie on that question at every step. The debrief has to say so, and talk about the shape and the cost, not about a gap that is not there.

## Results: the year, Day 180 at three sizes

The Day 180 dry runs above found no benefit from structure, on apps of about 1,000 lines in lane A and 1,500 in lane B. This round asks whether that changes as the apps grow: the same steps and the same frozen judge, on one pair of apps after 36, 54 and 72 requests, three runs at each. The hypothesis, the figures and the way to read them were committed before the backlog's second half existed ([pre-registration](aging.md#the-year-pre-registration)).

### The verdict: no difference shown

**Doubling the apps did not make lane A costlier to maintain than lane B.** Lane A went from 892 to 2,000 lines, with 1,713 of them in one file, and its changes stayed as good and nearly as quick.

| Per run, over steps 4 to 7 | Lane | After 36 | After 54 | After 72 | Growth of the median, 36 to 72 |
|---|---|---|---|---|---|
| Defects (own checks missed, plus regressions) | A | 0, 1, 1 | 1, 1, 1 | 0, 1, 2 | 0 |
| Defects | B | 2, 2, 1 | 2, 2, 2 | 2, 2, 2 | 0 |
| Of them, in rules the request states | A | 0, 0, 0 | 0, 0, 0 | 0, 0, 0 | 0 |
| Of them, in rules the request states | B | 1, 1, 1 | 1, 1, 1 | 1, 1, 1 | 0 |
| Agent time, s | A | 272, 280, 258 | 246, 279, 284 | 302, 327, 290 | +30 (×1.1) |
| Agent time, s | B | 572, 673, 596 | 694, 695, 718 | 775, 1,412, 850 | +254 (×1.4) |
| Premium requests | A | 4, 4, 4 | 4, 4, 4 | 4, 4, 4 | 0 |
| Premium requests | B | 8, 8, 8 | 8, 8, 8 | 8, 8, 8 | 0 |

- **Defects: no difference.** Neither median moves. The noise is 2 defects, so only a large change could have shown.
- **Agent time: no difference by the rule, and it leans against the hypothesis.** Lane B's time grew more, both in seconds and in proportion. The gap in growth, 225 seconds, is under the noise of 637, which comes from one lane B call that worked for 963 seconds. Every lane B run after 72 requests took longer than every one after 36.
- **The level.** Lane A has the lower median on defects and on time at every checkpoint. No old behaviour broke in either lane at any size.

### Every run

| After | Step | Lane | Own checks | Places changed | Extra app files | Agent time, s |
|---|---|---|---|---|---|---|
| 36 | 4 period | A | 8/8, 8/8, 8/8 | 2/2, 2/2, 2/2 | 0, 0, 0 | 90, 127, 93 |
| 36 | 4 period | B | 7/8, 7/8, 7/8 | 1/1, 1/1, 1/1 | 1, 1, 1 | 215, 254, 247 |
| 36 | 5 lost | A | 13/13, 12/13, 12/13 | 3/3, 2/3, 2/3 | 0, 0, 1 | 114, 83, 75 |
| 36 | 5 lost | B | 12/13, 12/13, 13/13 | 3/4, 3/4, 4/4 | 4, 4, 5 | 204, 211, 202 |
| 36 | 6 member page | A | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | 0, 0, 0 | 37, 40, 41 |
| 36 | 6 member page | B | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | 0, 0, 0 | 72, 88, 82 |
| 36 | 7 inventory | A | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | 1, 1, 1 | 32, 30, 48 |
| 36 | 7 inventory | B | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | 2, 2, 2 | 81, 120, 64 |
| 54 | 4 period | A | 8/8, 8/8, 8/8 | 3/3, 3/3, 3/3 | 0, 0, 0 | 105, 105, 113 |
| 54 | 4 period | B | 7/8, 7/8, 7/8 | 3/3, 3/3, 3/3 | 1, 1, 1 | 288, 275, 293 |
| 54 | 5 lost | A | 12/13, 12/13, 12/13 | 2/3, 2/3, 2/3 | 0, 0, 0 | 71, 71, 78 |
| 54 | 5 lost | B | 12/13, 12/13, 12/13 | 3/4, 3/4, 3/4 | 3, 4, 4 | 205, 191, 194 |
| 54 | 6 member page | A | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | 0, 0, 0 | 36, 63, 48 |
| 54 | 6 member page | B | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | 0, 0, 0 | 113, 139, 95 |
| 54 | 7 inventory | A | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | 1, 1, 1 | 34, 40, 46 |
| 54 | 7 inventory | B | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | 2, 2, 2 | 89, 91, 136 |
| 72 | 4 period | A | 8/8, 8/8, 8/8 | 5/5, 5/5, 3/5 | 0, 0, 0 | 98, 114, 92 |
| 72 | 4 period | B | 7/8, 7/8, 7/8 | 4/4, 4/4, 3/4 | 2, 1, 1 | 359, 992, 372 |
| 72 | 5 lost | A | 13/13, 12/13, 11/13 | 3/3, 2/3, 2/3 | 0, 1, 0 | 88, 127, 95 |
| 72 | 5 lost | B | 12/13, 12/13, 12/13 | 3/4, 3/4, 3/4 | 5, 5, 6 | 180, 211, 255 |
| 72 | 6 member page | A | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | 0, 0, 0 | 69, 50, 59 |
| 72 | 6 member page | B | 6/6, 6/6, 6/6 | 2/2, 2/2, 2/2 | 0, 0, 0 | 109, 107, 81 |
| 72 | 7 inventory | A | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | 1, 1, 1 | 46, 36, 44 |
| 72 | 7 inventory | B | 8/8, 8/8, 8/8 | 0/0, 0/0, 0/0 | 3, 2, 2 | 127, 102, 142 |

Regressions are 0 in all 72 results, so the share of the frozen tests lost is 0 too. No figure was `not confirmed`.

- **Lane B's one miss on step 4 is the same in all nine runs**, the supporter's renewal. Its app counts a renewal from the day it is made, not from the due date, since it fixed request 19's field bug, as `f2`'s lane B does. It is a stated rule and all of lane B's stated defects.
- **Every other miss is an open rule.** In 15 of the 18 results on step 5 a lost tool can still be edited, in both lanes alike. One lane A run also kept the lost tool's waitlist.

### What the judge does not see

This is an unplanned look, made after the results, and it decides nothing. At 72 requests lane A's app holds the loan period in five places, and in one run of three its agent left the two for kits at 7 days. A supporter who borrows a kit then gets 7 days instead of 14, and the kit ignores a booking it would run into. The lane's checks all passed, because no test of the step lends a kit. The same two paths were then tried in every run of both lanes at 54 and 72: the other eleven results are right, lane B's six among them. Lane B's one place still at 7 days has no effect.

That is the failure the workshop describes, a copy of a rule that a change forgets. It happened once in six lane A results, and only at the largest size. One case is a reason to test for it, not evidence of a rate.

### What the round cannot show

- Three runs at each size on one pair of apps show a large effect, not a small one.
- 2,000 lines is still an app this model can search and read at will. Nothing here speaks for one ten times larger, for a weaker model, or for people reading the code.
- The judge is the one written for the 36-request apps. It does not test the features that came later, which is where the one hidden bug was.
- [The pre-registration](aging.md#added-before-the-first-run) lists the other limits, and [the harness fault](aging.md#a-harness-fault-and-every-dry-run-again) says why the first three runs are void.

### What the room should take from it

The claim that messy code gets heavier to maintain as it grows is not supported here, at up to a year of requests. What the record does support is narrower: lane B's questions get right more of the rules nobody wrote down, during the year's building, and it pays for them with twice the requests and two to three times the agent time. The workshop's message is that narrower claim, below. A larger round is not needed for it.

## What asking caught, and what it cost

This is the evidence behind the workshop's message, and the only place the other pages take its numbers from. It reads the three factory runs of the year, `g1` to `g3` ([aging](aging.md#the-factory-runs-g1-to-g3)): Day 1's three steps and 72 requests, 75 changes in each lane, on the same model. Nothing was run again for it.

**The message.** A change request always leaves rules that nobody wrote down. An agent that asks before it builds gets more of them right, if a person who knows answers. It costs about twice the premium requests and about one more minute of agent time per change.

### What it caught

After the last request the hidden suite holds 57 tests of [open rules](../GLOSSARY.md), the ones no request states.

| Run | Lane A, open rules | Lane B, open rules | Lane A, stated rules | Lane B, stated rules |
|---|---|---|---|---|
| g1 | 30/57 | 42/57 | 170/178 | 171/178 |
| g2 | 29/57 | 39/57 | 170/178 | 164/178 |
| g3 | 32/57 | 40/57 | 170/178 | 171/178 |

Lane B is ahead by 12, 10 and 8 open rules, and still misses 15 to 18. On the rules the requests state, asking gained nothing: the lanes end level in two runs, and lane B is behind in one.

Four of the caught rules show it most plainly. In all three runs lane B asked, was given the card's line, and passed the rule's test when the request was built; lane A guessed, and failed it. Lane A still failed 13, 42 and 57 after the last request.

| Request | What it says | The rule nobody wrote down |
|---|---|---|
| 13 | A damaged tool can be retired | Whoever was waiting for it leaves the waitlist |
| 28 | A member can leave the library | They leave every waitlist too |
| 42 | The desk writes down donations | A donation may have no name |
| 57 | An expert tool needs a safety briefing | A second briefing keeps the first one's date |

### What it cost

| Run | Premium requests, A / B | Agent time in minutes, A / B | Lane B asked |
|---|---|---|---|
| g1 | 75 / 150 | 76 / 180 | 60 of 75 changes |
| g2 | 75 / 150 | 85 / 158 | 55 of 75 |
| g3 | 75 / 150 | 100 / 169 | 56 of 75 |

The time is the sum of the agent calls' own seconds in each `run.json`. It is the cost of all of lane B's structure: the questions, the spec, the tests and the gate. The question round alone is a call of about 23 seconds, the median in each run being 22 to 24. The minutes a person spends answering are not in it.

### Limits of this evidence

- **It is about asking, not about aging.** Whether messy code gets heavier to maintain was measured on one app pair, with three runs at each size, up to about 2,000 lines in lane A, and [no difference was shown](#the-verdict-no-difference-shown). In those Day 180 steps lane B caught no more than lane A, and still cost twice the requests.
- **One request, 54, slightly favours lane B.** Its wording costs a lane up to six stated-rule tests, in all three lane A runs and one of lane B's. It does not touch the open-rule counts. Without it lane A misses 4 stated rules in each run and lane B 7, 10 and 7.
- **Only lane B could be told.** Lane A never asks, so it passes an open rule only by guessing right. A question helps only when somebody who knows the answer gives it; here a second model picked the card's lines that answered it.
- **Not every rule lane B got right came from a question.** It built without asking in 15 to 20 of the 75 changes, and sometimes guessed right.
- **Three runs, one light model, one backlog.** They show a direction, not a rate for another model or another app.

## Limits

- The CLI's agent harness is not VS Code's. The results calibrate the steps, and the VS Code rehearsal is the real check.
- An agent may leave a process running in its lane, such as the app it started to try. The judge starts its own copy on a free port, so it is not affected, but nothing stops the stray process.
- The run uses the signed-in account's own premium requests. The harness never reads, prints or records a token.
