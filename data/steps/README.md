# Steps

One folder per step, `01` to `07`, and `rounds/` with each round's guide (`day1.md`, `day180.md`), which `scripts\open.bat` puts beside the round's two sandboxes as `GUIDE.md`. Steps 1 to 3 are Day 1, built from the starter; steps 4 to 7 are Day 180, on the aged apps. Which rung each step brings and where the design expected it to pay is in the [rung map](../../docs/rung-map.md). A round's guide, and every Day 1 step text, names no later round. Each step folder holds:

- `change-request.es.md`: the change request pasted into both workshop lanes, and `change-request.en.md`, its English text for the deck.
- `prompt-a.es.md`: lane A's prompt, the change request alone.
- `prompt-b.es.md`: lane B's prompt, the same change request with one or two lines about the step's rung. From step 2 it opens with the grill line, so lane B asks its question round at every step instead of guessing what the request leaves open. Step 6, a bug, also asks for a failing test before the fix.
- `rung/`: the template files `scripts\rung.bat N` copies into lane B, at the paths they take there.
- `rung-addition.md` (steps 2 to 7): only the lines the rung adds to lane B's `.github/copilot-instructions.md`, for a person who adapted theirs and merges by hand. The full file is in `rung/`.
- `answer-card.es.md` and `answer-card.en.md`: the step's rules and the contract's "Settled" answers, as the person in the room gives them when lane B asks. The dry run replies with the Spanish card ([dry run](../../docs/dry-run.md#what-one-step-does)).
- `slide.json`: the title, the change request's first paragraph, the rung's name and why it matters, and the debrief question, each in `es` and `en`. The deck is generated from it.

## How the texts are written

- A change request opens with one short paragraph, the one on the slide, then states its step's part of `docs/api-contract.md` in plain words: the endpoints exactly as the contract names them, their answers and the step's main rules.
- The contract's "Settled" answers are left out on purpose. They are what lane B's question round should surface, and what lane A answers silently. The answer card carries them, with the step's rules, for the person who answers lane B.
- Spanish is pasted; code, identifiers, endpoints and status words stay in English.
- Lane A's prompt is never weakened. A participant may add "por favor, escribe código limpio".
- Every rung builds on the ones before. `scripts\rung.bat` replaces a file still exactly as an earlier rung shipped it, and puts the new template beside a file the person changed.
- A rung's instruction lines fit in 15 lines and each rung document in 40, so the person reads it in the minute the step gives them.

The tests in `tests/unit/material/test_steps.py` hold every folder to this.

## The backlog

`backlog/` holds the aging factory's change requests, which make the Day 180 apps ([aging](../../docs/aging.md)). It has one folder per request, `01` to `72`, and `backlog.json`, which gives each request's title (the commit message), its kind and the rung that arrives with it. A request folder holds `change-request.{es,en}.md` and `answer-card.{es,en}.md`, written as a step's are. Where a rung arrives, it also holds `rung-lead.es.md`: the rung's lines for lane B. The prompts are not stored, because the factory builds them: lane A's is the change request, and lane B's is the grill line, then the rung's lines, then the change request. The rung's templates are the ones in `NN/rung/` of the step with the rung's number. `tests/unit/material/test_backlog.py` holds the folder to this, and the schedule to the [rung map](../../docs/rung-map.md).
