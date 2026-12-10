# Two Lanes

*Vibe architecting: same model, same task, different structure.*

An in-person, hands-on workshop. Each participant runs two GitHub Copilot sessions side by side, on the same light model, through seven change requests to one small FastAPI app (a community tool library):

- **Lane A** vibes: autopilot, one long chat, the request pasted verbatim.
- **Lane B** adds one piece of structure per step: instructions, a grill round, a gate, a state machine and glossary, a ratchet, decision records, reproduce-then-fix.

A hidden judge scores both lanes after each step, and the room watches the difference on a shared scoreboard.

**Status:** the repo holds the starter app, its API contract, the seven steps' material in [`steps/`](steps/README.md), the gate, the commands `setup`, `rung`, `rescue`, `bug`, `judge` and `selfcheck`, the [pre-work guide](docs/prework.md), the English and Spanish decks in [`deck/`](deck/README.md), and the sealed judge packs, rescues and solutions in [`vault/`](vault/README.md). The [open issues](https://github.com/ferraroroberto/two-lanes-workshop/issues) hold the build plan.

## Participant quick start

One week before the day, follow the [pre-work guide](docs/prework.md) (ES/EN): clone, set up, run `selfcheck.bat` and send its result.

Needs Windows, Git, Python 3.11 or newer and VS Code with GitHub Copilot.

```
git clone https://github.com/ferraroroberto/two-lanes-workshop
cd two-lanes-workshop
setup.bat
```

`setup.bat` creates the virtual environment and both workshop lanes outside the clone, under your user folder, and opens one VS Code window for each.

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
| `setup.bat` | One-time: virtual environment, install, create both lanes, open two windows |
| `rung.bat N` | Copy step N's rung templates into lane B, keeping any file the person changed |
| `judge.bat N` | Score both lanes for step N and copy the score line to the clipboard |
| `rescue.bat N` | Reset lane B to the start of step N |
| `bug.bat` | Replay the step 7 scenario in both lanes |
| `selfcheck.bat` | Check before the day that a laptop is ready: one line per check in `selfcheck-result.txt`, then `READY` or `NOT READY` |
| `gate.bat` | Inside lane B from step 3: lane B's own gate |

## Gate

```powershell
& .\scripts\verify-before-ship.ps1
```

It runs every stage, even after a failure, and ends with `GATE-RESULT: PASS` or `GATE-RESULT: FAIL`.

## More

- [Pre-work](docs/prework.md) and the [email that asks for it](docs/prework-email.md): what each participant does a week before.
- [Starter](starter/README.md): the tool library app both workshop lanes start from.
- [API contract](docs/api-contract.md): what the app must do at the end of each step.
- [Judge](docs/judge.md): what `judge.bat` measures and how it scores; the [score line](docs/score-line.md) it prints.
- [Workshop lanes](docs/lanes.md): what `setup.bat` creates and the VS Code settings of each lane.
- [Facilitator guide](docs/facilitator-guide.md): the run of show, the step loop, the failure playbook, the night-before checklist, the decks and the vault.
- [Dry run](docs/dry-run.md): agents run both lanes on the Copilot CLI, with the pinned model id.
- [Layout](docs/layout.md): where each kind of file goes.
- [Glossary](GLOSSARY.md): the words this repo uses.
- [Architecture](docs/architecture.mmd): how the parts connect.
