# Two Lanes

*Vibe architecting: same model, same task, different structure.*

An in-person, hands-on workshop. Each participant runs two GitHub Copilot sessions side by side, on the same light model, through seven change requests to one small FastAPI app (a community tool library):

- **Lane A** vibes: autopilot, one long chat, the request pasted verbatim.
- **Lane B** adds one piece of structure per step: instructions, a grill round, a gate, a state machine and glossary, a ratchet, decision records, reproduce-then-fix.

A hidden judge scores both lanes after each step, and the room compares them on a shared scoreboard.

## What it shows

**Asking questions catches rules nobody wrote down, and it has a price.** In three recorded runs of 75 changes each, the lane that asks got 42, 39 and 40 of 57 unwritten rules right, against 30, 29 and 32 for the lane that does not. One example: a request asked for a way to write down donations, and nobody said that a donation may have no name. It cost twice the premium requests, 150 against 75 per run, and 158 to 180 minutes of agent time against 76 to 100.

The limits: three runs, one light model, one backlog, and a person who knows the answers. One request (54) slightly favours the asking lane, on the rules that are written down. The workshop does not claim that messy code gets heavier to maintain: on one app pair, with three runs at each size up to about 2,000 lines, no difference was shown. The numbers and their source are in the [dry run](docs/dry-run.md#what-asking-caught-and-what-it-cost).

## How the day runs

The day has two rounds, each with a lane A and a lane B, so a participant works in four sandboxes: `day1\A`, `day1\B`, `day180\A` and `day180\B`, under `two-lanes` in their user folder. Each sandbox is a self-contained project with its own git history and its own `.venv`, and the agent session is opened inside one sandbox, so it sees only that context.

- **Day 1:** `scripts\open.bat day1` makes both sandboxes from the starter and opens their two windows. Both lanes build the tool library from the start.
- **Day 180:** `scripts\open.bat day180` asks for the password on the Day 180 slide and unpacks the apps as they stand in each lane after half a year of change requests, with their git history. Participants maintain them, and a tie between the lanes is an expected result; `scripts\reset.bat a` or `scripts\reset.bat b` puts a sandbox back at its aged commit.

A round exists on disk only once it is opened, and each round folder holds its two sandboxes and a short `GUIDE.md` only. Typed passwords and the downloaded packages live in a separate application folder that no sandbox walks up to. The gate's no-spoiler test proves that nothing sealed is reachable from a Day 1 sandbox ([workshop lanes](docs/lanes.md)).

**Status:** the repo holds the starter app, its API contract, the seven steps' material in [`data/steps/`](data/steps/README.md), the gate, the commands `setup`, `open`, `reset`, `rung`, `rescue`, `bug`, `judge` and `selfcheck`, the [pre-work guide](docs/prework.md), the English and Spanish decks in [`data/deck/`](data/deck/README.md), and the sealed judge packs, rescues, solutions and Day 180 round in [`data/vault/`](data/vault/README.md). The [open issues](https://github.com/ferraroroberto/two-lanes-workshop/issues) hold the build plan.

## Participant quick start

One week before the day, follow the [pre-work guide](docs/prework.md) (ES/EN): clone, install, open Day 1, run `.\scripts\selfcheck.bat` and send its result.

Needs Windows, Git, Python 3.11 or newer and VS Code with GitHub Copilot.

```
git clone https://github.com/ferraroroberto/two-lanes-workshop
cd two-lanes-workshop
.\setup.bat
.\scripts\open.bat day1
```

`.\setup.bat` is the one-time install: the virtual environment and the app's packages, downloaded once so that no round needs the network. `.\scripts\open.bat day1` makes Day 1's two sandboxes outside the clone, under your user folder, and opens one VS Code window for each.

## Facilitator quick start

```
git clone https://github.com/ferraroroberto/two-lanes-workshop
cd two-lanes-workshop
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

Then run the gate. Node (`npx`) is needed for its duplicate-code check, and the vault passwords for its vault stage ([facilitator guide](docs/facilitator-guide.md#vault)).

## Commands

| Command | What it does |
|---|---|
| `setup.bat` | One-time: virtual environment, install, download the app's packages for the sandboxes |
| `scripts\open.bat day1` | Make Day 1's two sandboxes from the starter and open their windows; run again, it only reopens them |
| `scripts\open.bat day180` | Unlock Day 180 with its slide's password and open its two windows |
| `scripts\reset.bat a` | Put Day 180's lane A (or `b`) back at its aged commit, keeping what was there on a branch |
| `scripts\rung.bat N` | Copy step N's rung templates into lane B, keeping any file the person changed |
| `scripts\judge.bat N` | Score both lanes for step N, in the step's round, and copy the score line to the clipboard |
| `scripts\rescue.bat N` | Reset Day 1's lane B to the start of step N (2 or 3); Day 180 uses `scripts\reset.bat` |
| `scripts\bug.bat` | Replay the step 7 scenario in both lanes |
| `scripts\selfcheck.bat` | Check before the day that a laptop is ready: one line per check in `selfcheck-result.txt`, then `READY` or `NOT READY` |
| `gate.bat` | Inside lane B from step 3: lane B's own gate |

## Gate

```powershell
& .\scripts\verify-before-ship.ps1
```

It runs every stage, even after a failure, and ends with `GATE-RESULT: PASS` or `GATE-RESULT: FAIL`.

## More

- [Pre-work](docs/prework.md) and the [email that asks for it](docs/prework-email.md): what each participant does a week before.
- [Starter](data/starter/README.md): the tool library app both workshop lanes start from.
- [API contract](docs/api-contract.md): what the app must do at the end of each step.
- [Judge](docs/judge.md): what `scripts\judge.bat` measures and how it scores; the [score line](docs/score-line.md) it prints.
- [Workshop lanes](docs/lanes.md): the rounds on disk, what `scripts\open.bat` does, and the VS Code settings of each lane.
- [Facilitator guide](docs/facilitator-guide.md): the run of show, the step loop, the failure playbook, the night-before checklist, the decks and the vault.
- [Dry run](docs/dry-run.md): agents run both lanes on the Copilot CLI, with the pinned model id.
- [Layout](docs/layout.md): where each kind of file goes.
- [Glossary](GLOSSARY.md): the words this repo uses.
- [Architecture](docs/architecture.mmd): how the parts connect.
