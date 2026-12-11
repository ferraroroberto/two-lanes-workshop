# Facilitator guide

Read it the night before and keep it open on the day. English throughout; the lines marked **ES** are said aloud in Spanish.

- [Run of show](#run-of-show)
- [What to say](#what-to-say)
- [The step loop](#the-step-loop)
- [Failure playbook](#failure-playbook)
- [A week before](#a-week-before)
- [Night-before checklist](#night-before-checklist)
- [The deck](#the-deck)
- [Vault](#vault)

## Run of show

10:00 to 14:00, with a 30-minute break. Both decks carry the same times in the corner of each slide.

| Time | Slides | Block | What happens | You do |
|---|---|---|---|---|
| 10:00–10:20 | 1–8 | Opening | "The model isn't smart enough" against structure. The ladder. The rules of the two lanes. The scoreboard QR on the stage. | Everyone joins the scoreboard with a nickname. |
| 10:20–10:35 | 9 | Setup, live | `git clone` → `setup.bat` → two VS Code windows → pick the model in both → `judge.bat 0` shows the starter passing 3/3 in both lanes. | Walk the room. Pre-work means this confirms the install rather than doing it. |
| 10:35–11:35 | 10–21 | Steps 1–4 | Borrow → waitlist → overdue → repair: four rounds of the step loop. | Password slide at minute 10 of each step; one debrief question per step. |
| 11:35–12:05 | 22 | Break | The scoreboard stays on the stage, so the gap after step 4 is the talk of the coffee. | Help anyone whose lane B needs `rescue.bat 5`. |
| 12:05–12:50 | 23–31 | Steps 5–7 | Tiers → rule change → field bug: the cumulative steps. | After step 6, show the room's largest lane A file next to the median lane B one. |
| 12:50–13:10 | 32–33 | Reveal | `judge.bat final`: the full suite on both lanes, the cost in prompts and the plain-language report. The final board shows the room average, A against B, step by step. | Three volunteers read their lane A summary aloud. Then ask: same model, so what made the difference? |
| 13:10–13:40 | 34 | Your repo | Each person opens one of their own repos and applies rungs 1 and 3 (an instruction file and one gate command), adapted from the templates. Pairs share one learning. | Send the cheat sheet as the take-home. It is not in this repo. |
| 13:40–14:00 | 35 | Q&A and survey | A private feedback form on facilitation-suite, then a 10-minute buffer for overruns. | Close on time. |

## What to say

### Opening (slides 1–8, 20 minutes)

- Start from the room's own complaint: "give me a smarter model, give me more tokens".
- State the claim as a question the room will answer, not as a result you already have.
- Lane A is not a straw man: everyone starts there, and "please write clean code" is allowed.
- On the scoreboard slide, wait until the stage shows people joining before moving on.

**ES:** «Cada vez que algo no sale, pedimos un modelo más listo. Hoy lo vamos a comprobar: mismo modelo, misma tarea, distinta estructura. Vais a tener dos sesiones de Copilot a la vez, en vuestro portátil.»

**ES:** «El carril A es como trabajamos casi todos el primer día. No es trampa ni sabotaje: pedid código limpio si queréis.»

### Setup (slide 9, 15 minutes)

1. `git clone`, then `setup.bat` and `open.bat day1` in the cloned folder.
2. Each VS Code window asks whether to trust the folder. Until the answer is yes, the agent is off ([workshop lanes](lanes.md#what-the-workspace-cannot-control)). Trusting the parent folder covers both.
3. Everyone picks **Microsoft AI Code Flash 2** in both windows.
4. `judge.bat 0` shows 3/3 in both lanes. Step 0 needs no password.

**ES:** «Confiad en las dos carpetas, elegid el mismo modelo en las dos ventanas y lanzad `judge.bat 0`. Los dos carriles tienen que dar 3 de 3.»

### Break (slide 22)

Leave the scoreboard on the stage.

**ES:** «Volvemos a las 12:05. Si vuestro carril B está roto, `rescue.bat 5` antes de volver.»

### Reveal (slides 32–33, 20 minutes)

- Show the final password slide, wait for `judge.bat final` on every laptop, then go to the question.
- Ask three volunteers to read their lane A summary aloud.
- The scoreboard takes steps 1 to 7 only, so the final run is read on each laptop and is not pasted.
- **If the two lanes score alike, say so.** The [dry run](dry-run.md#results-three-runs-steps-1-7) on the Copilot CLI showed exactly that. Then compare what the score does not carry: the questions lane B asked, the files each lane left behind, and what each person would trust.

**ES:** «Mismo modelo en las dos ventanas. ¿Qué ha marcado la diferencia? ¿Y dónde no la ha habido?»

### Your repo (slide 34, 30 minutes)

Open `steps/01/rung` and `steps/03/rung` on the projector as the templates. One instruction file and one gate command is enough to count as done.

**ES:** «Abrid un repositorio vuestro. Dos cosas: un archivo de instrucciones y una sola orden que diga si está bien. Luego, en parejas, contad una cosa que hayáis aprendido.»

### Close (slide 35)

Put the feedback form on the stage and say that the answers are private.

**ES:** «Unas preguntas rápidas; las respuestas solo las veo yo. Gracias.»

## The step loop

Identical for steps 1 to 7. Each step has three slides: the change request, the password and the debrief question.

| Minute | Room | Lane A window | Lane B window |
|---|---|---|---|
| 0–2 | The step slide: the change request and lane B's rung, with one sentence on why it matters | (nothing) | `rung.bat N` copies the rung's files in; read them for one minute |
| 2–3 | "Paste and go" in both windows | Paste `prompt-a.es.md` into the **same old chat**; autopilot runs | **New chat**; paste `prompt-b.es.md`; the agent asks **one round of at most 3** questions, the person answers from the step's answer card, it builds |
| 3–10 | Both agents work at once; anyone can try the page in the browser | "Fix it" follow-ups allowed | From step 3, the agent runs `gate.bat` until green |
| 10 | **Hard stop: the password slide** | `judge.bat N` scores both lanes, prints the summary and copies the score line | (same) |
| 11–12 | Paste the score line into the phone board; the judge also asks how many prompts each lane took | (nothing) | If lane B is broken: `rescue.bat N+1` now, so the next step starts clean |
| 12–15 | Debrief: two volunteers project A next to B, the step's one question, a quick look round the room | (nothing) | (nothing) |

**Hard rule:** at minute 10 everyone judges, whatever state the agents are in. Unfinished work scores what it scores.

**The answer cards.** The change request states the step's endpoints and main rules, and leaves out the contract's "Settled" answers: the edge cases, and what happens when two rules meet. Those, with the step's rules, are on the step's answer card, `answer-card.es.md` in the step's folder under `steps/` (English in `answer-card.en.md`). Each person has the seven cards printed, face down, and turns over the step's card when lane B asks its questions. They answer only what was asked, in their own words, as whoever asked for the change would. The card never goes into lane A: lane A gets the change request verbatim and settles the edge cases silently. A lane B that asks nothing gets no card either, and that is data for the debrief.

**The rules line.** From step 2 the judge's summary opens with two counts per lane: the rules the request states, and the rules it leaves to a question ([judge](judge.md#the-summary)). Read it out at the debrief. Lane A usually passes every stated rule, so the stated count shows it did what was asked; the open count shows where it guessed, and the step's card shows what it should have asked.

**ES:** «Minuto diez: parad y juzgad, esté como esté.»

**The scoreboard.** Phones can send only while the Score board item is on stage and capturing. Leave the password slide up for about a minute, then switch the projector to the stage, open the board and press Space to start the capture again. One item holds the board for the whole day.

Step by step:

- **Step 1** is the only time lane A opens a new chat.
- **Step 2:** walk the room during lane B's question round. A recommended answer can be wrong, so people should check it against the card before accepting it.
- **Step 7:** run `bug.bat` first, so everyone sees the bug in a lane, or sees that it does not happen.

## Failure playbook

| What happens | What to do |
|---|---|
| Lane B is broken | `rescue.bat N+1` at minute 11, with the step N password. It commits the broken state first, so it can be shown in the debrief. |
| Lane A will not start | It scores 0, and that is data. Lane A is never rescued. |
| The model is not available | Both lanes switch to the same fallback model. Never one lane only. |
| No network | Pre-work covers the clone and the packages. The agents still need the network to reach the model, so confirm it with the centre beforehand. |
| Someone is out of premium requests | Pair them with a neighbour. |
| You are running late | Cut the step 6 debrief to one volunteer. Never cut a step or move minute 10. |
| The agent is off | The folder is not trusted yet: trust it and open a new chat. |
| Lane B never asks a question | Check that `chat.autoReply` is off in that person's user settings. Otherwise it is data: the card stays face down, and lane B guesses like lane A. |
| Lane A asks for approval at every command | A user- or machine-level setting has switched auto-approval off, in both lanes. They approve by hand and carry on. |
| `open.bat day1` stops on a commit | A global git hook rejected the sandbox's first commit; the message on screen is the hook's. Nothing was left on disk, so `open.bat day1` can simply be run again. |
| `judge.bat` refuses the password | Check the step number against the slide. A password opens only its own step. |
| The scoreboard refuses a line | Paste both lines, as copied. If the clipboard failed, copy them from the screen. |

## A week before

- [ ] Prepare the facilitation-suite feedback form that takes the self-check result: one text field, plus how you will know who sent it.
- [ ] Send [the pre-work email](prework-email.md) with the date, the deadline and the form's link.
- [ ] Read what comes back. Anything other than `READY` gets a reply before the day; the [pre-work guide](prework.md#if-a-line-fails) says what each line needs.

## Night-before checklist

- [ ] Pull `main`, then run the gate: `& .\scripts\verify-before-ship.ps1` ends with `GATE-RESULT: PASS`.
- [ ] If a step, a rung or the contract changed, [rebuild the vault](#rebuilding-after-editing-a-step) and commit it.
- [ ] Check the passwords file is there ([where the passwords live](#where-the-passwords-live)), with a copy somewhere safe.
- [ ] Print the seven answer cards (`steps/01` to `07`, `answer-card.es.md`) for every participant, one set each, plus a spare set.
- [ ] Put the passwords in the deck: `& .\.venv\Scripts\python.exe -m scripts.build_deck --passwords`.
- [ ] Open `deck/slideshow.html` and `deck/slideshow_es.html`, page through both, and read every password slide with nobody watching.
- [ ] Prepare the facilitation-suite session: a Join slide, one Score board item and one Feedback form item. Check that a phone can join from outside your network.
- [ ] Save the session's join QR as `deck/assets/scoreboard-qr.png`, or plan to show the Join slide from the stage.
- [ ] Send the [score line example](score-line.md#examples) from your own phone, then hide it on the board.
- [ ] On your own laptop: the model is still offered in VS Code, and `judge.bat 0` shows 3/3 in both lanes.
- [ ] Pack the charger, the clicker and the display adapter.

After the day, delete `deck/passwords.local.js`.

## The deck

`deck/slideshow.html` is the English deck and `deck/slideshow_es.html` the Spanish one. Open either from the file system; no server and no build is needed to present.

| Keys | Do |
|---|---|
| Right, Down, Space, Enter, Page Down | Next slide |
| Left, Up, Backspace, Page Up | Previous slide |
| Home, End | First and last slide |

A presenter clicker sends Page Up and Page Down. The slide number stays in the address, so a reload keeps the place. For full screen, use the browser's own key (F11).

**The password slides** show `••••` unless `deck/passwords.local.js` exists. `--passwords` writes it from the passwords file; git ignores it. It holds the step and final passwords, never the facilitator one. Advancing past a step slide shows that step's password, so do not click ahead.

**Changing a slide.** The step slides come from each step's `slide.json`; every other text is in `deck/slides.json`. Then rebuild, and commit the generated files; the gate's `deck` stage fails on a stale one.

```powershell
& .\.venv\Scripts\python.exe -m scripts.build_deck
```

### Illustrations

Each slot is a square PNG, 800 × 800, with a transparent background, in `deck/assets/`. A missing file shows a placeholder with its name, so a drawing is added by saving the file; no HTML changes. They are original drawings, each checked for rights before it is committed, because the repo is public.

| File in `deck/assets/` | Slide |
|---|---|
| `title.png` | Title |
| `ask.png` | "We need a smarter model" |
| `premise.png` | The premise |
| `ladder.png` | The ladder |
| `lane-a.png` | Lane A |
| `lane-b.png` | Lane B |
| `rules.png` | The rules |
| `scoreboard-qr.png` | The scoreboard: the session's join QR, not a drawing; git ignores it |
| `setup.png` | Setup |
| `step-01.png` | Step 1 |
| `step-02.png` | Step 2 |
| `step-03.png` | Step 3 |
| `step-04.png` | Step 4 |
| `step-05.png` | Step 5 |
| `step-06.png` | Step 6 |
| `step-07.png` | Step 7 |
| `debrief.png` | Every debrief slide |
| `break.png` | Break |
| `reveal.png` | The reveal |
| `your-repo.png` | Your repo |
| `qa.png` | Q&A and survey |

## Vault

`vault/` holds everything sealed, as AES-256 zips that are safe to publish:

| Zip | Holds | Opens with |
|---|---|---|
| `judge-01.zip` … `judge-07.zip` | the contract tests for steps 1 to N | the step N slide password |
| `judge-final.zip` | the tests for every step | the final slide password |
| `rescue-02.zip` … `rescue-07.zip` | lane B at the start of step N: the step N−1 solution and rungs 1 to N−1 | the step N−1 slide password |
| `solutions.zip` | all of `facilitator/source/`: the contract tests and a solution per step | the facilitator password |

File names inside a zip can be listed without its password; their content cannot be read.

### Where the passwords live

In `facilitator/passwords.env`, which git ignores: `STEP_1` to `STEP_7`, `FINAL` and `FACILITATOR`. They are never committed, written in an issue or a PR, or passed on a command line. The file is the only copy, so keep another one somewhere safe: without it the committed zips cannot be opened or checked.

The commands look for the file named by the `TWO_LANES_PASSWORDS` variable, and otherwise for `facilitator/passwords.env` in this checkout or, from a git worktree, in the primary checkout.

For a new set, delete the file and run the first command below, then rebuild and put the new passwords on the slides.

```powershell
& .\.venv\Scripts\python.exe -m scripts.build_vault --new-passwords   # writes the file once, never overwrites it
& .\.venv\Scripts\python.exe -m scripts.build_vault                   # builds, checks, then replaces vault/
& .\.venv\Scripts\python.exe -m scripts.build_vault --check           # checks the committed zips
```

### Rebuilding after editing a step

The source of truth is `facilitator/source/`, git-ignored: `judge/step_NN_*.py` ([judge.md](judge.md), "Writing a judge pack") and `solution-01/` … `solution-07/`. On a fresh machine, get it back by extracting `solutions.zip` there with the facilitator password (7-Zip opens it).

The zip travels with git and the folder does not. If someone else has rebuilt the vault since you last edited, your folder is older and the check says it differs: extract `solutions.zip` into an empty folder in its place **before** editing or building, or the build puts the old solutions back.

1. Edit the contract, the change request, the rung template, the tests or the solutions.
2. A rung template lives in the `rung/` folder of its step under `steps/`. Copy a changed one into the solutions of that step and later ones.
3. Run the build. It writes nothing unless every check passes.
4. If a `slide.json` changed, [rebuild the decks](#the-deck).
5. Commit the changed zips.

### What the check proves

The gate runs `--check` as its `vault` stage; the build runs the same checks before it replaces a zip.

- The vault holds exactly these zips, each opens with its password and is sealed with AES-256.
- Every zip matches what `solutions.zip` and today's rung templates give, so an edited rung without a rebuild fails. A local `facilitator/source/` must match too.
- Each solution scores 100% on its step's tests through the real judge, with the page check ✓ and one status spelling, and from step 3 its own `gate.bat` ends `GATE PASS`.
- The real rescue, run on a broken lane B, restores a lane that scores 100% on the previous step.
- No password appears in a tracked file or in the branch's history.

Without the passwords file the stage prints `vault: not confirmed (no passwords)` and fails the gate. It is never reported as a pass.
