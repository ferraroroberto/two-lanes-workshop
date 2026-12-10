# Dry run

Before anyone runs the workshop, agents run it end to end on the GitHub Copilot CLI, on the same light model in both workshop lanes. The question is whether lane A degrades while lane B holds. The harness is `src/workshop/dryrun/`. It is facilitator tooling that participants never run.

## The model

| Fact | Value |
|---|---|
| Model | Microsoft AI Code Flash 2 |
| Copilot CLI id | `mai-code-2-flash` |
| CLI version | 1.0.124 |
| Probe date | 2026-12-10 |
| Multiplier | 1 premium request per model call (the probe's usage file: 1 request, cost 1) |

The CLI rejects an unknown id with `Model "<id>" is not available.` and does not list the valid ones. `mai-code-flash-2` and `microsoft-ai-code-flash-2` were rejected this way. The working id is the one the CLI's own model picker stores.

Each call's usage file gives the session's totals so far, not that call's alone: requests, premium requests and AI credits (`totalNanoAiu`, 10⁹ to a credit). On an account billed in AI credits the premium-request figure is still reported, and the budget guard counts it.

## Running it

From the clone, with the vault passwords file in place ([facilitator guide](facilitator-guide.md#vault)) and the CLI signed in:

```powershell
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --steps 1-4
& .\.venv\Scripts\python.exe -m src.workshop.dryrun --resume-run <name> --steps 1-7
```

| Option | Meaning |
|---|---|
| `--steps 1-4` | The steps to run, as a range or one step. A new run starts at step 1, because every step builds on the ones before it. |
| `--run <name>` | The new run's name. The default is the date and time. |
| `--resume-run <name>` | Continue a run that was killed, or extend one to more steps. Finished phases are skipped. A phase that was cut off is redone from that lane's commit at its start. |
| `--budget 200` | Refuse to start when the estimate is over this many premium requests. |
| `--model` | The CLI model id. The default is the pinned one above. A resumed run keeps the model it started with. |
| `--timeout 30` | Minutes one agent call may take. A call that runs over is stopped and recorded as `timed_out`, and the step is judged as it stands. |

Before it starts, the run prints its estimate: steps × 2 lanes × about 5 calls × the multiplier. Without the passwords file it stops before spending anything and reports `not confirmed`.

## What one step does

1. **Lane A.** It sends `prompt-a.es.md` with `--yolo --autopilot`. Step 1 opens the run's session with `--session-id <fixed id>`, and every later step sends `--resume <same id>`: one chat for the day, as in the room.
2. **Lane B.** It copies the rung in (`rung N`) and commits it. Then it opens a new session with `prompt-b.es.md`, `--yolo` and `--no-ask-user`, so the question round comes back as text instead of a form nobody can answer. Then it sends `acepto tus recomendaciones` with `--resume` to that session, and lane B builds.
3. **After both lanes.** It saves each lane's diff since the start of the step (lane B's since its rung) and commits it in the lane. Then it runs `judge N` with the step's password, never touching the clipboard.

Every call also passes `--output-format json`, which keeps the event stream and the session id the CLI reports, plus `--share <transcript>` and `--usage-output-file <file>`. The issue's `-s` is not used: the JSON stream replaces it. Lane A's usage for a step is the session total minus the total after the step before. Lane B's is its session's total. A figure the CLI does not report is recorded as `unknown`, never 0.

## Where things go

- **Lanes:** created by `setup` with no windows, in the system temp folder under `two-lanes-dryrun/<run>/`. That is outside the clone, as in the room. The judge's typed passwords and `results.jsonl` sit beside them. A step's password is stored only just before that step is judged.
- **The CLI's profile:** `copilot-profile/` beside the lanes is the CLI's home for the run. The facilitator's own skills, instructions and session history therefore stay out of both lanes, which see only what a participant's fresh install sees. Sign-in is held by the operating system, so it still works. The lanes' `.venv` is first on the PATH, as the VS Code lane settings make it.
- **Records:** `dryrun/runs/<run>/`, which git ignores:
  - `run.json`: every number per step and lane. That covers the session id sent and reported, whether lane A resumed and stayed in one session, whether lane B's session was new, wall-clock seconds, exit codes, timeouts, usage, the diff file and the judge's score line, summary and pass counts. It is saved after every phase.
  - `a-0N.md`, `b-0N.questions.md`, `b-0N.md`: the transcripts.
  - `*.events.jsonl` and `*.stderr.txt`: what each call printed.
  - `*.usage.json`: what each call reported spending.
  - `a-0N.diff` and `b-0N.diff`: each lane's diff.
  - `judge-0N.json`: the judge's full record.

## Limits

- The CLI's agent harness is not VS Code's. The results calibrate the steps, and the VS Code rehearsal is the real check.
- An agent may leave a process running in its lane, such as the app it started to try. The judge starts its own copy on a free port, so it is not affected, but nothing stops the stray process.
- The run uses the signed-in account's own premium requests. The harness never reads, prints or records a token.
