# Facilitator guide

Read it the night before and keep it open on the day. English throughout; the lines marked **ES** are said aloud in Spanish.

- [The message](#the-message)
- [Run of show](#run-of-show)
- [What to say](#what-to-say)
- [The Day 1 step loop](#the-day-1-step-loop)
- [The Day 180 step loop](#the-day-180-step-loop)
- [Failure playbook](#failure-playbook)
- [A week before](#a-week-before)
- [Night-before checklist](#night-before-checklist)
- [The deck](#the-deck)
- [Vault](#vault)

## The message

**Asking questions catches rules nobody wrote down, and here is what it costs.** Everything said in the room serves that sentence. The numbers come from [the recorded runs](dry-run.md#what-asking-caught-and-what-it-cost), never from memory:

- **What it caught.** Three runs of 75 changes each. Lane B, which asks, got 42, 39 and 40 of 57 unwritten rules right; lane A got 30, 29 and 32. On the rules the requests state, asking gained nothing: 171, 164 and 171 of 178, against 170 in every lane A run.
- **What it cost.** 150 premium requests against 75 in each run, and 158 to 180 minutes of agent time against 76 to 100: one more request and about one more minute per change.
- **The limits, said with it every time.** Three runs, one light model, one backlog. One request (54) slightly favours lane B, on the stated rules only. A question helps only when a person who knows answers it.

**Never say that messy code gets heavier to maintain, or that lane A ages worse.** It was measured, on one app pair with three runs at each size up to about 2,000 lines, and [no difference was shown](dry-run.md#the-verdict-no-difference-shown). If someone says it from the floor, answer that it may be true of larger apps, and that this workshop has no evidence for it.

## Run of show

10:00 to 14:00, with a 30-minute break. Both decks carry the same times in the corner of each slide. The day has two rounds: Day 1, where both lanes build the app from the start, and Day 180, where they maintain the app that each lane reached after half a year of change requests ([rung map](rung-map.md)).

| Time | Slides | Block | What happens | You do |
|---|---|---|---|---|
| 10:00–10:20 | 1–9 | Opening | "The model isn't smart enough", or did nobody tell it the rule? The two rounds. The ladder. The rules of the two lanes. The scoreboard QR on the stage. | Everyone joins the scoreboard with a nickname. |
| 10:20–10:35 | 10 | Setup, live | `git clone` → `.\setup.bat` → `.\scripts\open.bat day1` → two VS Code windows → pick the model in both → `.\scripts\judge.bat 0` shows the starter passing 3/3 in both lanes. | Walk the room. Pre-work means this confirms the install rather than doing it. |
| 10:35–11:20 | 11–19 | Day 1, steps 1–3 | Borrow and return → waitlist → overdue and fees: three rounds of the [Day 1 step loop](#the-day-1-step-loop). | Password slide at minute 10 of each step; one debrief question per step. |
| 11:20–11:35 | 20–23 | Day 1 debrief and fast-forward | "Lane B did paperwork." Then six months pass: where the aged apps came from, and the Day 180 password. | Show an aged app's `git log`. Everyone runs `.\scripts\open.bat day180` before the break. |
| 11:35–12:05 | 24 | Break | `.\scripts\open.bat day180` finishes installing. The scoreboard stays on the stage. | Help anyone whose Day 180 did not open. |
| 12:05–13:05 | 25–40 | Day 180, steps 4–7 | Four rounds of the [Day 180 step loop](#the-day-180-step-loop), each with a prediction first. | Prediction slide before anyone pastes; password slide at minute 10; the room's prediction is revealed in the debrief. |
| 13:05–13:20 | 41–45 | Reveal | What the questions caught and what they cost, which rung caught what, the control step, and the aged apps' git history. | Three volunteers read their lane A summary aloud. Say which step was the control only now. |
| 13:20–13:45 | 46 | Your repo | Each person opens one of their own repos and applies rungs 1, 2 and 3 (an instruction file, the question round and one gate command), adapted from the templates. Pairs share one learning. | Send the cheat sheet as the take-home. It is not in this repo. |
| 13:45–14:00 | 47 | Feedback and buffer | A private feedback form on facilitation-suite (5 minutes), then a 10-minute buffer for overruns. | Close on time. |

**Timings.** Every step is 15 minutes in both rounds: 3 × 15 on Day 1 and 4 × 15 on Day 180, so the blocks add up to the clock above and the last block keeps its 10-minute buffer. In the three Day 180 dry runs on the sealed round the longest step took 4.4 minutes of agent time, lane B's question round included (lane B's step 4), and lane A's longest took 1.5 ([Day 180 dry runs](dry-run.md#results-day-180-three-runs-on-the-sealed-round)), so every step fits the 7-minute stop with the minute-10 judge and the debrief after it. Lane B takes two to three times as long as lane A on every step, so expect it to finish later and say so in the debrief.

**Not confirmed yet.**

- The Day 180 timings come from the Copilot CLI dry runs. A rehearsal in VS Code has not been made: it confirms the minutes per block, and that a new chat in both lanes is enough to keep one Day 180 step from carrying into the next.

## What to say

### Opening (slides 1–9, 20 minutes)

- Start from the room's own complaint: "give me a smarter model, give me more tokens".
- Then ask the workshop's question, on the premise slide: which rules did nobody write down, does asking catch them, and what does it cost? Leave it as a question; the recorded numbers wait for slide 42.
- Say the shape of the day once, on the rounds slide: build it today, then jump six months and maintain it.
- Lane A is not a straw man: everyone starts there, and "please write clean code" is allowed.
- On the scoreboard slide, wait until the stage shows people joining before moving on.

**ES:** «Cada vez que algo no sale, pedimos un modelo más listo. Pero ¿y si la regla que falta no la escribió nadie? Hoy vamos a ver qué descubre un agente que pregunta, y cuánto cuesta. Vais a tener dos sesiones de Copilot a la vez, en vuestro portátil.»

**ES:** «Hoy hay dos rondas: primero construimos la app, y luego saltamos seis meses y la mantenemos.»

**ES:** «El carril A es como trabajamos casi todos el primer día. No es trampa ni sabotaje: pedid código limpio si queréis.»

### Setup (slide 10, 15 minutes)

1. `git clone`, then `.\setup.bat` and `.\scripts\open.bat day1` in the cloned folder. PowerShell needs the `.\` before every command.
2. In each VS Code window, press **Restricted Mode** in the bottom bar, then **Trust**. Until then the agent is off, and VS Code may not ask ([workshop lanes](lanes.md#what-the-workspace-cannot-control)).
3. Everyone picks **MAI Code 2 Flash** in both windows. **MAI Code 2**, next to it in the list, is another model, and a new window may open on a different one.
4. `.\scripts\judge.bat 0` shows 3/3 in both lanes. Step 0 needs no password.

**ES:** «Confiad en las dos carpetas, elegid MAI Code 2 Flash en las dos ventanas, no MAI Code 2, y lanzad `.\scripts\judge.bat 0`. Los dos carriles tienen que dar 3 de 3.»

### Day 1 debrief and the fast-forward (slides 20–23, 15 minutes)

1. **The debrief (slide 20, 5 minutes).** Ask what lane B read and wrote before its first line, and how much longer it took. Let people say "paperwork", and do not defend it or promise that the next round pays it back. Then ask what its questions caught: read the open-rule count from the judge's summary, and which answer from the card surprised them. Those two, the catch and the cost, are the day's message.
2. **Six months (slide 21, 1 minute).** Say that the room now holds two apps that lived through half a year of change requests, and that it will maintain them, not build them. The drawing shows lane A's workshop in a mess: say that it is a joke, not a result.
3. **Where the aged apps came from (slide 22, 2 minutes).** Say four things, in this order, so nobody reads lane A as a straw man:
   - A real agent made them, with the same model and the same change requests in each lane (the factory, [aging](aging.md)).
   - Lane A had plain prompts. Lane B climbed each rung at the request where the [rung map](rung-map.md) puts it.
   - Nobody wrote lane A badly on purpose, and no request was tuned so that lane A fails. Do not say that it aged worse: the runs do not show it.
   - Every request is one commit, so the history is real. Run `git log --oneline` in an aged app on the projector, from your own laptop with Day 180 already open.
4. **The Day 180 password (slide 23, 7 minutes).** Everyone runs `.\scripts\open.bat day180`, types the password and trusts both folders. The installs finish during the break, so a wrong password or a sandbox that will not start shows up while there is time to fix it.

**ES:** «El carril B ha hecho papeleo, ¿verdad? Guardad esa sensación: ahora saltamos seis meses.»

**ES:** «Estas apps no las ha escrito nadie a mano. Las hizo un agente real, con el mismo modelo y las mismas peticiones en los dos carriles. Y el historial de git es el de verdad.»

### Break (slide 24)

Leave the scoreboard on the stage.

**ES:** «Volvemos a las 12:05. Si vuestro Día 180 no se ha abierto, decidlo ahora.»

### Reveal (slides 41–45, 15 minutes)

- Start from the question slide: what did the questions catch in this room, and what did they cost? Take both from the judge's open-rule counts and the prompts each lane took.
- On slide 42, set the room beside the recorded runs. Read the catch, the cost and the limits together, all from [the message](#the-message). One rule to tell as a story: the request asked for a way to write down donations, and nobody wrote down that a donation may have no name. Lane B asked in all three runs and got it right; lane A never did.
- On slide 43, go through the rungs the judge's numbers showed in this room. Do not claim a rung caught something the numbers do not show.
- On slide 44, say which Day 180 step was the control, what each lane did there and whether lane B tied. The facilitator's sealed material names it; no public file does. Do it only now, after the room has predicted every step.
- On slide 45, run `git log --oneline` in lane B's aged app and find where a rung arrived; the rung schedule is in [aging](aging.md#the-backlog).
- **If the two lanes score alike, say so.** The [Day 180 dry runs](dry-run.md#results-day-180-three-runs-on-the-sealed-round) broke no old behaviour in either lane at any step, so a room that predicted "lane B breaks fewer" is likely to see a tie on that question, with lane A level or ahead on the step's own checks and lane B slower. What differed was shape: where a rule is written, how many places a change had to reach, how many files it touched. Then compare what the score does not carry: the questions lane B asked, the files each lane left behind, and what each person would trust. Talk about the questions and the cost, not about a gap that is not there. A different shape is something to look at, not proof that the next change is harder.

**ES:** «Mismo modelo en las dos ventanas. ¿Qué regla que nadie había escrito descubrió una pregunta? ¿Y cuánto costó?»

**ES:** «Preguntar cuesta el doble de peticiones y un minuto más por cambio. ¿Cuándo os compensa?»

### Your repo (slide 46, 25 minutes)

Open `data/steps/01/rung`, `data/steps/02/rung` and `data/steps/03/rung` on the projector as the templates. An instruction file that tells the agent to ask before it builds, and one gate command, is enough to count as done. The question round is the part the evidence supports, so nobody leaves without it.

**ES:** «Abrid un repositorio vuestro. Dos cosas: un archivo de instrucciones que le diga al agente que pregunte antes de construir, y una sola orden que diga si está bien. Luego, en parejas, contad una cosa que hayáis aprendido.»

### Close (slide 47)

Say the message once more, then put the feedback form on the stage and say that the answers are private.

**ES:** «Si os lleváis una sola cosa: antes de construir, que el agente pregunte. Descubre reglas que nadie escribió, y ya sabéis lo que cuesta.»

**ES:** «Unas preguntas rápidas; las respuestas solo las veo yo. Gracias.»

## The Day 1 step loop

Identical for steps 1 to 3. Each step has three slides: the change request, the password and the debrief question.

| Minute | Room | Lane A window | Lane B window |
|---|---|---|---|
| 0–2 | The step slide: the change request and lane B's rung, with one sentence on why it matters | (nothing) | `.\scripts\rung.bat N` copies the rung's files in; read them for one minute |
| 2–3 | "Paste and go" in both windows | Paste `prompt-a.es.md` into the **same old chat**; autopilot runs | **New chat**; paste `prompt-b.es.md`; the agent asks **one round of at most 3** questions, the person answers from the step's answer card, it builds |
| 3–10 | Both agents work at once; anyone can try the page in the browser | "Fix it" follow-ups allowed | From step 3, the agent runs `gate.bat` until green |
| 10 | **Hard stop: the password slide** | `.\scripts\judge.bat N` scores both lanes, prints the summary and copies the score line | (same) |
| 11–12 | Paste the score line into the phone board; the judge also asks how many prompts each lane took | (nothing) | After steps 1 and 2, if lane B is broken: `.\scripts\rescue.bat N+1` now, so the next step starts clean |
| 12–15 | Debrief: two volunteers project A next to B, the step's one question, a quick look round the room | (nothing) | (nothing) |

**Hard rule:** at minute 10 everyone judges, whatever state the agents are in. Unfinished work scores what it scores.

**The answer cards.** The change request states the step's endpoints and main rules, and leaves out the contract's "Settled" answers: the edge cases, and what happens when two rules meet. Those, with the step's rules, are on the step's answer card, `answer-card.es.md` in the step's folder under `data/steps/` (English in `answer-card.en.md`). Each person has the step cards printed, face down, and turns over the step's card when lane B asks its questions. They answer only what was asked, in their own words, as whoever asked for the change would. The card never goes into lane A: lane A gets the change request verbatim and settles the edge cases silently. A lane B that asks nothing gets no card either, and that is data for the debrief.

**The rules line.** From step 2 the judge's summary opens with two counts per lane: the rules the request states, and the rules it leaves to a question ([judge](judge.md#the-summary)). Read it out at the debrief. Lane A usually passes every stated rule, so the stated count shows it did what was asked; the open count shows where it guessed, and the step's card shows what it should have asked. This line is the workshop's message in numbers, so read it before the totals, and read the minutes and prompts beside it.

**ES:** «Minuto diez: parad y juzgad, esté como esté.»

**The scoreboard.** Phones can send only while the Score board item is on stage and capturing. Leave the password slide up for about a minute, then switch the projector to the stage, open the board and press Space to start the capture again. One item holds the board for the whole day.

Step by step:

- **Step 1** is the only time lane A opens a new chat on Day 1, and the one where lane B writes its layout map.
- **Step 2:** walk the room during lane B's question round. A recommended answer can be wrong, so people should check it against the card before accepting it.
- **Step 3:** from here lane B's agent runs `gate.bat`. There is no rescue after it: Day 180 starts from the aged apps, not from lane B's step 3.

## The Day 180 step loop

Identical for steps 4 to 7, on the aged apps. Each step has four slides: the change request, the prediction, the password and the debrief. Each step starts from the aged app in both lanes, not from the step before, so each result stands on its own.

| Minute | Room | Lane A window | Lane B window |
|---|---|---|---|
| 0–1 | The step slide: the change request. From the second Day 180 step, everyone resets first | `.\scripts\reset.bat a` | `.\scripts\reset.bat b` |
| 1–2 | **The prediction slide.** Everyone answers on the phone, before anything is pasted: which lane will break fewer old behaviours? | (nothing) | (nothing) |
| 2–3 | "Paste and go" in both windows | **New chat**; paste `prompt-a.es.md`; autopilot runs | **New chat**; paste `prompt-b.es.md`; the agent asks **one round of at most 3** questions, the person answers from the step's answer card, it builds |
| 3–10 | Both agents work at once | "Fix it" follow-ups allowed | The agent runs `gate.bat` until green |
| 10 | **Hard stop: the password slide** | `.\scripts\judge.bat N` scores both lanes, prints the summary with the maintenance checks and copies the score line | (same) |
| 11–12 | Paste the score line into the phone board; the judge also asks how many prompts each lane took | (nothing) | (nothing) |
| 12–15 | **Reveal the room's prediction on the stage**, then the judge's numbers. Two volunteers project A next to B, the step's one question, and the room names the rung that caught it | (nothing) | (nothing) |

**The numbers to read out.** The summary adds, per lane ([judge](judge.md#day-180-maintenance-checks)): the step's own checks, the places changed out of the places expected, the places still holding the old rule, the old rule found elsewhere (a heuristic), the app files touched beyond the places, and the regressions, each named. Read the regressions first: they are what the room predicted.

**"Said unsure".** The judge prints `unknown` for whether the agent said it was unsure before changing a rule that conflicts with an earlier decision, because a script cannot read it from the editor. The room answers it on the phones with the board's "asked or warned" question, and that answer is self-reported: say so when you read it. If the question is not on the stage, ask for a show of hands and say the same.

**The prediction.** It is a `prediction` item on the facilitation-suite board, one per Day 180 step, with three buttons: lane A, lane B, a tie. Open its capture on the prediction slide, before anything is pasted, and close it when the agents start: an answer after that is refused, so nobody bets with the result in hand. After `.\scripts\judge.bat N`, read which lane broke fewer old behaviours from the summary's regressions and press that verdict on the capture card; the stage shows the room's split beside it. The board's session setup and phone controls are described in facilitation-suite, not here. If the item is missing from your session, take the prediction by a show of hands.

**Naming the rung.** Use lane B's side of the story: which file, record or check it had because of a rung. Where lane B got no help from its structure, say so. A tie is a result. Say nothing about which step is the control until the reveal.

**ES:** «Antes de pegar nada: apostad en el móvil qué carril romperá menos cosas.»

**ES:** «¿Qué peldaño lo ha detectado? Y si ninguno ayudó, también vale decirlo.»

**Resets.** `.\scripts\reset.bat a` and `.\scripts\reset.bat b` put each lane back at its aged commit (`day-180`) and keep what was there on a `before-reset-…` branch, so a lane's last step is still there to show.

## Failure playbook

| What happens | What to do |
|---|---|
| Lane B is broken on Day 1 | `.\scripts\rescue.bat N+1` at minute 11 after steps 1 and 2, with the step N password. It commits the broken state first, so it can be shown in the debrief. |
| Lane A will not start | It scores 0, and that is data. Lane A is never rescued. |
| The model is not available | Both lanes switch to the same fallback model. Never one lane only. |
| No network | Pre-work covers the clone and the packages, and opening a round needs no network. The agents still need the network to reach the model, so confirm it with the venue beforehand. |
| Someone is out of premium requests | Pair them with a neighbour. |
| You are running late | Cut the debriefs to one volunteer, then shorten Your repo. The buffer is for overruns. Never cut a step or move minute 10. |
| The agent is off | The folder is not trusted yet: press **Restricted Mode** in the bottom bar, then **Trust**, and open a new chat. |
| Lane B never asks a question | Check that `chat.autoReply` is off in that person's user settings. Otherwise it is data: the card stays face down, and lane B guesses like lane A. |
| Lane A asks for approval at every command | A user- or machine-level setting has switched auto-approval off, in both lanes. They approve by hand and carry on. |
| `.\scripts\open.bat day1` stops on a commit | A global git hook rejected the sandbox's first commit; the message on screen is the hook's. Nothing was left on disk, so `.\scripts\open.bat day1` can simply be run again. |
| `.\scripts\judge.bat` refuses the password | Check the step number against the slide. A password opens only its own step. |
| The scoreboard refuses a line | Paste both lines, as copied. If the clipboard failed, copy them from the screen. |

### Rounds

| What happens | What to do |
|---|---|
| A wrong round password | `.\scripts\open.bat day180` says that password does not open `day180.zip`, and writes nothing. Check it is the Day 180 slide's, not a step's, then run it again. A password that opened is remembered, so a second run does not ask. |
| `.\scripts\open.bat` says the app's packages are not downloaded | That laptop skipped pre-work. `.\setup.bat` needs the network once; after it, both rounds open with none. |
| A sandbox that will not start | Run `.\scripts\open.bat day1` or `.\scripts\open.bat day180` again. It installs only what is missing, reopens the two windows and never replaces a sandbox. If the app still does not start, the judge scores that lane 0 ("app did not start"), which is data. Pair the person with a neighbour for the step. |
| A lane ran out of time | The hard rule stands: judge at minute 10. On Day 1, lane B is rescued after steps 1 and 2. On Day 180 there is nothing to rescue: the next step opens with `.\scripts\reset.bat a` and `.\scripts\reset.bat b`. |
| Someone ran `.\scripts\rescue.bat 4` to `7` on Day 180 | It refuses and touches nothing: Day 180 has no rescue, because each step starts from the aged app. `.\scripts\reset.bat b` puts lane B back there. |
| Day 180 did not open at the break | Run `.\scripts\open.bat day180` in the break: the sandboxes are built in a hidden folder and moved into place only when whole, so a failed run leaves nothing to clean. |

## A week before

A participant ends the day with four sandboxes: `day1\A`, `day1\B`, `day180\A` and `day180\B`, each with its own `.venv`. Pre-work makes the packages and the first pair. `.\setup.bat` creates the clone's `.venv` and downloads the app's packages once into a per-user folder, and `.\scripts\open.bat day1` builds Day 1's two sandboxes from them. The Day 180 pair cannot be made in advance, because that round is sealed until its password is shown. `.\scripts\open.bat day180` builds it on the day from the same downloaded packages, with no network. So the self-check's `App packages downloaded` line decides whether Day 180 opens ([pre-work](prework.md)).

- [ ] Prepare the facilitation-suite feedback form that takes the self-check result: one text field, plus how you will know who sent it.
- [ ] Send [the pre-work email](prework-email.md) with the date, the deadline and the form's link.
- [ ] Read what comes back. Anything other than `READY` gets a reply before the day; the [pre-work guide](prework.md#if-a-line-fails) says what each line needs.

## Night-before checklist

- [ ] Pull `main`, then run the gate: `& .\scripts\verify-before-ship.ps1` ends with `GATE-RESULT: PASS`.
- [ ] If a step, a rung or the contract changed, [rebuild the vault](#rebuilding-after-editing-a-step) and commit it.
- [ ] Check the passwords file is there ([where the passwords live](#where-the-passwords-live)), with a copy somewhere safe.
- [ ] Print the answer cards (`data/steps/01` to `07`, `answer-card.es.md`) for every participant, one set each, plus a spare set.
- [ ] Put the passwords in the deck: `& .\.venv\Scripts\python.exe -m scripts.build_deck --passwords`.
- [ ] Open `data/deck/slideshow.html` and `data/deck/slideshow_es.html`, page through both, and read every password slide with nobody watching. Slide 23 reads the key `DAY180`, which is in the passwords file once the Day 180 round is sealed: it shows `••••` when the key is missing. Do not go to the room with `••••` on it.
- [ ] Prepare the facilitation-suite session: a Join slide, one Score board item, a prediction question before each Day 180 step, and one Feedback form item. Check that a phone can join from outside your network.
- [ ] Save the session's join QR as `data/deck/assets/scoreboard-qr.png`, or plan to show the Join slide from the stage.
- [ ] Send the [score line example](score-line.md#examples) from your own phone, then hide it on the board.
- [ ] On your own laptop: the model is still offered in VS Code, `.\scripts\judge.bat 0` shows 3/3 in both lanes, and Day 180 is open, so `git log --oneline` runs in both aged apps for slide 22.
- [ ] Pack the charger, the clicker and the display adapter.

After the day, delete `data/deck/passwords.local.js`.

## The deck

`data/deck/slideshow.html` is the English deck and `data/deck/slideshow_es.html` the Spanish one. Open either from the file system; no server and no build is needed to present.

| Keys | Do |
|---|---|
| Right, Down, Space, Enter, Page Down | Next slide |
| Left, Up, Backspace, Page Up | Previous slide |
| Home, End | First and last slide |

A presenter clicker sends Page Up and Page Down. The slide number stays in the address, so a reload keeps the place. For full screen, use the browser's own key (F11).

**The password slides** show `••••` unless `data/deck/passwords.local.js` exists. `--passwords` writes it from the passwords file; git ignores it. It holds the step and final passwords, never the facilitator one. A password slide follows the request slide on Day 1 and the prediction slide on Day 180, so do not click ahead of the minute.

**Changing a slide.** The step slides come from each step's `slide.json`; every other text is in `data/deck/slides.json`, with the texts of each round's steps under `steps`. Then rebuild, and commit the generated files; the gate's `deck` stage fails on a stale one.

```powershell
& .\.venv\Scripts\python.exe -m scripts.build_deck
```

### Illustrations

Each slot is a PNG in `data/deck/assets/`. A missing file shows a placeholder with its name, so a drawing is added by saving the file; no HTML changes. They are original drawings, each checked for rights before it is committed, because the repo is public. Most slots are square, 800 × 800, with a transparent background. The eight scene images (`step-01.png` to `step-07.png` and `fast-forward.png`) are 16:9, 3840 × 2160, on the deck's warm-pink background, and show the two lanes' crews side by side; the prompt behind each is in `data/deck/prompts/`.

| File in `data/deck/assets/` | Slide |
|---|---|
| `title.png` | Title |
| `ask.png` | "We need a smarter model" |
| `premise.png` | The premise |
| `rounds.png` | The two rounds |
| `ladder.png` | The ladder, and the reveal's rung list |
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
| `predict.png` | Every Day 180 prediction slide |
| `debrief.png` | Every step's debrief slide, and the Day 1 debrief |
| `fast-forward.png` | The fast-forward and where the aged apps came from |
| `break.png` | Break |
| `reveal.png` | The reveal, the control and the git history |
| `your-repo.png` | Your repo |
| `qa.png` | Q&A and survey |

## Vault

`data/vault/` holds everything sealed, as AES-256 zips that are safe to publish:

| Zip | Holds | Opens with |
|---|---|---|
| `judge-01.zip` … `judge-03.zip` | the contract tests for steps 1 to N | the step N slide password |
| `judge-04.zip` … `judge-07.zip` | step N's own tests, the hidden suite in force at the freeze (Day 1's packs and the backlog's files) and step N's places record | the step N slide password |
| `judge-final.zip` | the same as `judge-07.zip`: the final run adds up the day's cost | the final slide password |
| `rescue-02.zip`, `rescue-03.zip` | lane B at the start of step N: the step N−1 solution and rungs 1 to N−1. Day 180 has none | the step N−1 slide password |
| `day180.zip` | the Day 180 round: the shipped run's two aged sandboxes, `A/` and `B/`, with their git history and the commit tagged `day-180` | the Day 180 slide password |
| `solutions.zip` | all of `facilitator/source/`: the contract tests, a solution per step, the hidden suite, and the Day 180 round with its places records and the control record | the facilitator password |

File names inside a zip can be listed without its password; their content cannot be read.

### Where the passwords live

In `facilitator/passwords.env`, which git ignores: `STEP_1` to `STEP_7`, `FINAL`, `DAY180` and `FACILITATOR`. They are never committed, written in an issue or a PR, or passed on a command line. The file is the only copy, so keep another one somewhere safe: without it the committed zips cannot be opened or checked.

The commands look for the file named by the `TWO_LANES_PASSWORDS` variable, and otherwise for `facilitator/passwords.env` in this checkout or, from a git worktree, in the primary checkout.

For a new set, delete the file and run the first command below, then rebuild and put the new passwords on the slides.

```powershell
& .\.venv\Scripts\python.exe -m scripts.build_vault --new-passwords   # writes the file once, never overwrites it
& .\.venv\Scripts\python.exe -m scripts.build_vault                   # builds, checks, then replaces data/vault/
& .\.venv\Scripts\python.exe -m scripts.build_vault --check           # checks the committed zips
```

### Rebuilding after editing a step

The source of truth is `facilitator/source/`, git-ignored: `judge/step_NN_*.py` ([judge.md](judge.md), "Writing a judge pack"), `solution-01/` … `solution-07/`, the hidden suite in `backlog/`, and `day180/`. Solutions 4 to 7 are the backlog's reference app with that one step made. `day180/` holds the frozen aged lanes `A/` and `B/` with `freeze.json`, written by `python -m scripts.freeze_day180 --run <run>` from the run that ships ([aging](aging.md#the-selection-rule)), each step's `places-NN.json`, and `control.md`, the sealed record of the control step. On a fresh machine, get it back by extracting `solutions.zip` there with the facilitator password (7-Zip opens it).

The zip travels with git and the folder does not. If someone else has rebuilt the vault since you last edited, your folder is older and the check says it differs: extract `solutions.zip` into an empty folder in its place **before** editing or building, or the build puts the old solutions back.

1. Edit the contract, the change request, the rung template, the tests or the solutions.
2. A rung template lives in the `rung/` folder of its step under `data/steps/`. Copy a changed one into the solutions of that step and later ones.
3. Run the build. It writes nothing unless every check passes.
4. If a `slide.json` changed, [rebuild the decks](#the-deck).
5. Commit the changed zips.

### What the check proves

The gate runs `--check` as its `vault` stage; the build runs the same checks before it replaces a zip.

- The vault holds exactly these zips, each opens with its password and is sealed with AES-256.
- Every zip matches what `solutions.zip` and today's rung templates give, so an edited rung without a rebuild fails. A local `facilitator/source/` must match too.
- Each solution scores 100% on its step's tests through the real judge, with the page check ✓ and one status spelling, and step 3's own `gate.bat` ends `GATE PASS`. From step 4 the score counts the tests in force: the step's own and the hidden suite, less what the backlog retired and what the step's rule replaces.
- The real rescue, run on a broken lane B, restores a lane that scores 100% on the previous step. Only Day 1 has rescues.
- `day180.zip` holds both aged sandboxes with their git history, byte for byte as frozen.
- No password appears in a tracked file or in the branch's history.

Without the passwords file the stage prints `vault: not confirmed (no passwords)` and fails the gate. It is never reported as a pass.
