# Layout

The repo is a CLI-driven workshop with no long-lived server, so `.fleet.toml` declares the `pipeline-cli` shape. This page is the source of truth for paths. A folder or file below that does not exist yet is created at the path shown.

```
two-lanes-workshop/
  README.md  CLAUDE.md  AGENTS.md  GLOSSARY.md  .fleet.toml  requirements.txt
  setup.bat  open.bat  reset.bat  rung.bat  judge.bat  rescue.bat  bug.bat  selfcheck.bat
  src/workshop/        the CLI package, run as `python -m src.workshop <command>`
                       (setup, open, reset, rung, judge, rescue, bug, selfcheck)
    judge/             runner, page check, metrics, summary sentences
      step0/           step 0's contract tests, which need no password
    dryrun/            Copilot CLI harness
  starter/             the app both workshop lanes start from (never edited live)
  steps/01 ... 07/     change-request.{es,en}.md, prompt-a.es.md, prompt-b.es.md, answer-card.{es,en}.md,
                       rung/, slide.json
                       and rung-addition.md from step 2 (steps/README.md);
                       01 to 03 are Day 1, 04 to 07 are Day 180 (docs/rung-map.md)
    rounds/            day1.md and day180.md, each round's GUIDE.md
    backlog/           the aging factory's change requests, 01 ... 72, and backlog.json (docs/aging.md)
  vault/               encrypted zips (judge, rescue, solutions, the Day 180 round)
  deck/                slideshow.html (EN) and slideshow_es.html, their data and scripts; assets/ for illustrations,
                       prompts/ for the prompt behind each one
  scripts/             facilitator tooling (vault and deck builds) and the gate with its ratchets
  tests/               unit/<domain>/ and api/ tests for src/workshop, scripts and the workshop material
  docs/                layout.md, architecture.mmd, rung-map.md, ratchet rules, workshop documents
  .ratchets/           ratchet baselines
  facilitator/source/  plain-text contract tests and solutions, the factory's hidden suite with its
                       reference app in backlog/, and in day180/ the frozen aged lanes A/ and B/, their
                       freeze.json, each step's places record and the control record, git-ignored
  facilitator/passwords.env  the vault passwords, git-ignored
  dryrun/runs/         dry-run transcripts and results, git-ignored; checkpoints/NN/ holds the aged apps frozen
                       after request NN, their places records and a vault of their own
  selfcheck-result.txt the result `selfcheck` writes for the person to send, git-ignored
```

## Where new code goes

- A new command: a subcommand of the one entry point in `src/workshop/`, plus its one-line `.bat` wrapper at the root.
- Judge and dry-run code: their subpackages under `src/workshop/`.
- Facilitator tooling that participants never run: `scripts/`, run from the root as `python -m scripts.<name>`.
- Tests: `tests/<level>/<domain>/` (`unit` or `api`), mirroring what they test, with their sample data under `tests/fixtures/`. The starter's own tests stay inside the starter, because they travel with it into both workshop lanes.
- Anything a workshop lane receives: `starter/` or a step's `rung/` folder, never `src/`.
- Which rung lane B meets at which step, and where the design expected each to pay: [rung-map.md](rung-map.md).
- The rounds live under the participant's user folder, outside the clone, one folder per opened round with a sandbox per workshop lane, each with its own `.venv`. The typed passwords and the downloaded packages live in a per-user application folder that is not a parent of any sandbox ([lanes.md](lanes.md)).

## Declared exceptions

Extra root folders:

- `starter/`: a self-contained project that is copied out of the clone, so it keeps its own app and tests.
- `steps/`: per-step teaching material mixing Markdown, templates and slide data.
- `vault/`: binary encrypted zips.
- `deck/`: the two HTML decks, their images and the prompts behind them. `slideshow.html`, `deck.js`, `deck.css` and `slides.json` are edited by hand; `scripts/build_deck.py` writes the rest. `passwords.local.js` and `assets/scoreboard-qr.png` are local and git-ignored.

Extra root files: `setup.bat`, `open.bat`, `reset.bat`, `rung.bat`, `judge.bat`, `rescue.bat`, `bug.bat` and `selfcheck.bat`. Participants type these in the folder they have just cloned, so they sit at the root.
