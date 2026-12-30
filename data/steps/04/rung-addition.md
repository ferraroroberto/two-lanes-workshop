# Rung 4: the lines it adds to lane B's instructions

For a lane B whose `.github/copilot-instructions.md` you adapted: merge these lines by hand. The full file is in `rung/.github/copilot-instructions.md`.

A new section, after `## Before editing`:

```markdown
## Words and states
- Use the words in GLOSSARY.md; never a word from an Avoid list.
- A tool's status comes only from derive_status(), and status
  strings live only in the ToolStatus type (docs/state-machine.md).
```
