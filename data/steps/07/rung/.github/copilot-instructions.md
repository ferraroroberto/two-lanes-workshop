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
- A bug: first a test that reproduces it; run it and show it fails.
  Then fix it and show the same test passes.

## Words and states
- Use the words in GLOSSARY.md; never a word from an Avoid list.
- A tool's status comes only from derive_status(), and status
  strings live only in the ToolStatus type (docs/state-machine.md).

## Decisions
- Read docs/adr/ before changing a rule. A rule change starts with a
  new ADR (copy docs/adr/0000-template.md), then the code.

## Definition of done
- Run gate.bat and paste its last line. Done = `GATE PASS`.
  Never claim "tests pass" without that line.
- Every new rule gets a test.
- gate.bat runs ratchet.py: a file stays within 400 lines, a function
  within 50. Split, never grow. Never edit the baseline or re-run --init.

## Lessons
- YYYY-MM-DD: <what went wrong> -> <the rule that prevents it>
