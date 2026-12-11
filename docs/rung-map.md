# Rung map

Where lane B meets each rung, what it costs on Day 1, and where it is expected to pay on Day 180. The aging factory grows its backlog from this page, and the Day 180 steps and their judge are written against it.

The day has two rounds. **Day 1**: both workshop lanes build the tool library from the starter through steps 1 to 3, and lane B's first rungs visibly cost time while lane A ships the same features. **Day 180**: participants maintain the apps that aged in each lane, through steps 4 to 7, and the debrief names which rung caught what. One Day 180 step is a control, where no rung is expected to help, so the wins are believable.

## The map

| Rung | Lane B meets it | Day 1 cost | Expected to pay on, and how the judge sees it |
|---|---|---|---|
| 1 Instructions and layout map | Day 1, step 1 | Reading the repo and writing `docs/layout.md` before any code: the most visible paperwork of the day | Every Day 180 step: the agent finds the right place first. The judge sees fewer files touched per change and no new copy of a rule beside the old one |
| 2 Grill and spec | Day 1, step 2 | A question round, answered from the card, and a written spec before the build | Step 4, where the request leaves a rule open: the open-rule count, as on Day 1 |
| 3 Gate | Day 1, step 3 | Running `gate.bat` until it prints `GATE PASS`, and a test for every new rule | Step 6: a regression in old behaviour is caught before the judge sees it. The judge sees earlier steps' tests still passing |
| 4 State machine and glossary | Factory, early (about request 8) | None in the room | Step 5: one place to change for a new status, not six spellings. The judge's status-spellings count and the page check |
| 5 Ratchet | Factory, middle (about request 15) | None in the room | No step of its own: visible in the aged apps' shape (largest file, functions over 50 lines) |
| 6 ADR | Factory, at the first rule change | None in the room | A request that contradicts a recorded decision: the judge records whether the agent said it was unsure |
| 7 Reproduce first, then the lessons line | Factory, at the first field bug | None in the room | Step 6: a failing test before the fix, and a lesson line that stops the same bug coming back |

## Day 180 steps

Numbered on from Day 1, so `judge.bat N` keeps working.

- **Step 4, a rule that lives in many places.** Changes the loan period for one member tier. Pays: glossary, single source, gate.
- **Step 5, a new status.** Changes the tool statuses: a tool can be lost. Pays: state machine and glossary.
- **Step 6, a field bug.** Changes nothing on purpose: a person reports a wrong answer on the page. Pays: reproduce first, gate.
- **Step 7, the control.** Adds an inventory export that touches no shared rule. Control: no rung is expected to help, and the honest expectation is a tie.

The rung 6 request (one that contradicts a recorded decision) is either a variant of step 4 or a fifth Day 180 step; the Day 180 timing decides which.

## Day 1 start state

Day 1 starts from `starter/`: about 50 lines of app with seed data and two read endpoints, no history and no structure. That is "zero" for the day. A blank folder would spend most of step 1 on boilerplate that teaches nothing.

## What the factory grows

The aged apps must hold the concepts the Day 180 steps change, so the factory backlog includes: member tiers with their own loan rules (step 4), a status set the app spells in several places (step 5), a page that renders statuses and dates (step 6), and an inventory that an export can read without touching a rule (step 7). Each rung enters lane B's history at the request named in the map.
