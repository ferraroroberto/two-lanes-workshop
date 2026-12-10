# Tool Library: how we work

## Language
- Code, identifiers, comments, commit messages, docs, API: English.
- Talk to the user in Spanish.

## Before editing
- Read docs/layout.md first. Search before writing a new helper.
- If anything in the request is ambiguous, ask ONE round of numbered
  questions, each with your recommended answer, then build.
- A new feature follows prompts/grill.md: questions, then a spec
  in docs/specs/, then the build.

## Definition of done
- Run gate.bat and paste its last line. Done = `GATE PASS`.
  Never claim "tests pass" without that line.
- Every new rule gets a test.

## Lessons
- (step 7 adds the first lesson)
