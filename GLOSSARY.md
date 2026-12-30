# Glossary

This repo's own words. Read it, and the fleet glossary (`docs/fleet-glossary.md`), before naming anything. A fleet term is used as the fleet glossary defines it and never defined here again. Add a term when a decision settles it, in the PR that applies it. Format: docs/glossary.md in project-scaffolding.

The fleet glossary's "lane" is a coding-agent session working an issue. The workshop's two sides are a different thing, so they carry their own term.

**Workshop lane**: One of the two sides every participant runs, each with its own Copilot session on the same model. Lane A is vibe coding; lane B adds one rung per step.\
_Spellings_: lane A, lane B

**Round**: One of the day's two halves, Day 1 and Day 180, each worked in both workshop lanes. A round exists on disk only once `scripts\open.bat` opens it, as a folder holding its two sandboxes and its guide.

**Day 1**: The first round: both workshop lanes build the app from the starter.\
_Spellings_: day1 (its folder and command argument)

**Day 180**: The second round: both workshop lanes maintain the app as it aged in that lane, unlocked from the vault with its git history.\
_Spellings_: day180 (its folder and command argument), day-180 (the git tag on the aged commit)

**Sandbox**: One workshop lane of one round on the participant's disk, such as `day1\A`: a self-contained project with its own git history and `.venv`, where one agent session is opened.

**Step**: One of the 15-minute blocks, numbered 1 to 7, each with its change request; steps 1 to 3 are worked in Day 1 and steps 4 to 7 in Day 180. Step 0 is the untouched starter.

**Rung**: The one piece of structure lane B gains at a step, shipped as template files the participant copies in and adapts.

**Change request**: The text that states what a step must add to the app, pasted identically into both workshop lanes. The bare word `task` stays allowed for the workshop's title ("same model, same task, different structure"), so only phrases that point at one are avoided.\
_Avoid_: ticket, a task, the task, this task, each task

**Backlog**: The aging factory's ordered change requests, standing for half a year of a tool library, in `data/steps/backlog/`.

**Aging factory**: The dry run carried on past Day 1 through the backlog, which produces the Day 180 apps with their git history (`docs/aging.md`).

**Hidden suite**: The factory's contract tests, one sealed file per backlog request, run on both workshop lanes after every request.

**Judge pack**: The encrypted set of contract tests for one step, which the judge runs against both workshop lanes.\
_Avoid_: test pack

**Open rule**: A rule the change request leaves to a question: one of the contract's "Settled" answers, which the step's answer card carries. Its judge-pack test is marked `open_rule`, and the judge's summary counts it apart from the rules the request states.

**Rescue**: Resetting lane B to the reference state at the start of a step, after committing the broken state. Lane A is never rescued.

**Checkpoint**: The reference app as it stands at the end of a step, which the gate holds to that step's judge pack and which rescue restores from.

**Vault**: The folder of AES-encrypted zips holding the judge packs, the rescues, the solutions and the sealed Day 180 round.

**Score line**: The short text the judge prints with both workshop lanes' results for a step, which the participant pastes into the scoreboard.\
_Avoid_: scoreline, result line
