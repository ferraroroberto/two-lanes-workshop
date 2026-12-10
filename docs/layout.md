# Layout

The repo is a CLI-driven workshop with no long-lived server, so `.fleet.toml` declares the `pipeline-cli` shape. This page is the source of truth for paths. A folder or file below that does not exist yet is created at the path shown.

```
two-lanes-workshop/
  README.md  CLAUDE.md  AGENTS.md  GLOSSARY.md  .fleet.toml  requirements.txt
  setup.bat  rung.bat  judge.bat  rescue.bat  bug.bat  selfcheck.bat
  src/workshop/        the CLI package, run as `python -m src.workshop <command>`
                       (setup, rung, judge, rescue, bug, selfcheck)
    judge/             runner, page check, metrics, summary sentences
      step0/           step 0's contract tests, which need no password
    dryrun/            Copilot CLI harness
  starter/             the app both workshop lanes start from (never edited live)
  steps/01 ... 07/     change-request.{es,en}.md, prompt-a.es.md, prompt-b.es.md, answer-card.{es,en}.md,
                       rung/, slide.json
                       and rung-addition.md from step 2 (steps/README.md)
  vault/               encrypted zips (judge, rescue, solutions)
  deck/                slideshow.html (EN) and slideshow_es.html, their data and scripts; assets/ for illustrations
  scripts/             facilitator tooling (vault and deck builds) and the gate with its ratchets
  tests/               tests for src/workshop and scripts
  docs/                layout.md, architecture.mmd, ratchet rules, workshop documents
  .ratchets/           ratchet baselines
  facilitator/source/  plain-text contract tests and solutions, git-ignored
  facilitator/passwords.env  the vault passwords, git-ignored
  dryrun/runs/         dry-run transcripts and results, git-ignored
  selfcheck-result.txt the result `selfcheck` writes for the person to send, git-ignored
```

## Where new code goes

- A new command: a subcommand of the one entry point in `src/workshop/`, plus its one-line `.bat` wrapper at the root.
- Judge and dry-run code: their subpackages under `src/workshop/`.
- Facilitator tooling that participants never run: `scripts/`, run from the root as `python -m scripts.<name>`.
- Tests: `tests/`, mirroring what they test, with their sample data under `tests/fixtures/`. The starter's own tests stay inside the starter, because they travel with it into both workshop lanes.
- Anything a workshop lane receives: `starter/` or a step's `rung/` folder, never `src/`.
- The workshop lanes themselves live under the participant's user folder, outside the clone, with their shared `.venv` and the typed vault passwords beside them ([lanes.md](lanes.md)).

## Declared exceptions

Extra root folders:

- `starter/`: a self-contained project that is copied out of the clone, so it keeps its own app and tests.
- `steps/`: per-step teaching material mixing Markdown, templates and slide data.
- `vault/`: binary encrypted zips.
- `deck/`: the two HTML decks and their images. `slideshow.html`, `deck.js`, `deck.css` and `slides.json` are edited by hand; `scripts/build_deck.py` writes the rest. `passwords.local.js` and `assets/scoreboard-qr.png` are local and git-ignored.

Extra root files: `setup.bat`, `rung.bat`, `judge.bat`, `rescue.bat`, `bug.bat` and `selfcheck.bat`. Participants type these in the folder they have just cloned, so they sit at the root.
