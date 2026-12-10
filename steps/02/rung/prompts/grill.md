# Grill: questions before code

Use this for every new feature. One round of questions, never two.

1. Read the request, docs/layout.md and the code the change touches.
2. List what the request leaves open: edge cases, who may do what, what
   happens to existing data, what the page shows. Skip what it already says.
3. Ask ONE round of numbered questions, at most 7. Give each one your
   recommended answer, so the user can reply "ok" or change only some.
4. Stop and wait for the answers. No code yet.
5. Write the spec in docs/specs/, named after the step and the feature
   (step 2: docs/specs/02-waitlist.md), with three sections:
   - `## Goal`: one or two sentences.
   - `## Out of scope`: what this change does not do.
   - `## Acceptance checks`: one line per rule, each one a test you will write.
6. Build it, with a test for each acceptance check.
