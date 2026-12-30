# Grill: questions before code

Use this for every new feature. One short round of questions, never two.

1. Read the request, docs/layout.md and the code the change touches.
2. List the rules the request leaves open: who may do what, edge cases,
   what happens to existing data. Skip anything the request already says.
3. Ask at most 3 numbered questions, the riskiest open rule first: the one
   that changes the most behaviour if guessed wrong. Give each your
   recommended answer, so the user can reply "ok" or change only some.
   Nothing open? Say so in one line.
4. Stop and wait for the answers. No code yet.
5. Write the spec in docs/specs/, named after the step and the feature
   (step 2: docs/specs/02-waitlist.md), with two sections:
   - `## Goal`: one sentence.
   - `## Acceptance checks`: one line per rule, each one a test you will write.
6. Build it, with a test for each acceptance check.
