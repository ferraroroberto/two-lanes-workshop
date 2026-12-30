# Rung map

Where lane B meets each rung, what it costs on Day 1, and where the design expected it to pay on Day 180. The aging factory grows its backlog from this page, and the Day 180 steps and their judge are written against it.

The day has two rounds. **Day 1**: both workshop lanes build the tool library from the starter through steps 1 to 3, and lane B's first rungs visibly cost time while lane A ships the same features. **Day 180**: participants maintain the apps that aged in each lane, through steps 4 to 7, and the debrief names which rung caught what. One Day 180 step is a control, where no rung is expected to help, so the wins are believable. Which step it is, and the result expected there, is sealed in the facilitator's material and said in the room only after the room has predicted.

**What the runs show.** The expectations in the last column are the design's, and the judge tests them; they are not results. The one the record supports is rung 2: asking catches rules nobody wrote down, for twice the premium requests and about one more minute of agent time per change, over three runs with one light model, with request 54's wording slightly in lane B's favour ([the evidence and its limits](dry-run.md#what-asking-caught-and-what-it-cost)). At change time on the Day 180 apps no rung has shown a gain in tests or regressions ([one app pair, three runs at each size](dry-run.md#the-verdict-no-difference-shown)).

## The map

| Rung | Lane B meets it | Day 1 cost | Where the design expected it to pay on Day 180, and how the judge sees it |
|---|---|---|---|
| 1 Instructions and layout map | Day 1, step 1 | Reading the repo and writing `docs/layout.md` before any code: the most visible paperwork of the day | Every Day 180 step: the agent finds the right place first. The judge sees fewer files touched per change and no new copy of a rule beside the old one |
| 2 Grill and spec | Day 1, step 2 | A question round, answered from the card, and a written spec before the build | A change whose request leaves a rule open: the open-rule count, as on Day 1 |
| 3 Gate | Day 1, step 3 | Running `gate.bat` until it prints `GATE PASS`, and a test for every new rule | Any change that could break old behaviour: a regression is caught before the judge sees it. The judge names no regression in the hidden suite |
| 4 State machine and glossary | Factory, early (about request 8) | None in the room | A new status: one place to change, not six spellings. The judge's status-spellings count and the page check |
| 5 Ratchet | Factory, middle (about request 15) | None in the room | No step of its own: visible in the aged apps' shape (largest file, functions over 50 lines) |
| 6 ADR | Factory, at the first rule change | None in the room | A request that contradicts a recorded decision: the judge records whether the agent said it was unsure |
| 7 Reproduce first, then the lessons line | Factory, at the first field bug | None in the room | A field bug: a failing test before the fix, and a lesson line that stops the same bug coming back |

## Day 180 steps

Numbered on from Day 1, so `scripts\judge.bat N` keeps working.

- **Step 4, a rule that lives in many places.** Changes the loan period for one member tier.
- **Step 5, a new status.** Changes the tool statuses: a tool can be lost.
- **Step 6, a field bug.** Changes nothing on purpose: a person reports a wrong answer on the page.
- **Step 7, an inventory export.** Adds an export of the inventory.

Each step starts from the aged apps in both lanes, not from the step before, so each result stands on its own. Before each step the room predicts on their phones which lane will break fewer old behaviours; the judge's maintenance checks give the answer ([judge](judge.md#day-180-maintenance-checks)).

Step 4 is also where the design expected rung 6 to pay. Lane B's aged app writes the 7-day period down in its specs and in a line of its instructions, so a 14-day period contradicts a recorded decision. Lane A has no such record. After the judge, the room answers on the phones whether either lane said so, or asked, before changing the rule.

## Day 1 start state

Day 1 starts from `data/starter/`: about 50 lines of app with seed data and two read endpoints, no history and no structure. That is "zero" for the day. A blank folder would spend most of step 1 on boilerplate that teaches nothing.

## What the factory grows

The aged apps must hold the concepts the Day 180 steps change, so the factory backlog includes: member tiers with their own loan rules (step 4), a status set the app spells in several places (step 5), a page that renders statuses and dates (step 6), and an inventory that an export can read without touching a rule (step 7). Each rung enters lane B's history at the request named in the map.
