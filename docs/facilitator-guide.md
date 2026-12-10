# Facilitator guide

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
4. Commit the changed zips.

### What the check proves

The gate runs `--check` as its `vault` stage; the build runs the same checks before it replaces a zip.

- The vault holds exactly these zips, each opens with its password and is sealed with AES-256.
- Every zip matches what `solutions.zip` and today's rung templates give, so an edited rung without a rebuild fails. A local `facilitator/source/` must match too.
- Each solution scores 100% on its step's tests through the real judge, with the page check ✓ and one status spelling, and from step 3 its own `gate.bat` ends `GATE PASS`.
- The real rescue, run on a broken lane B, restores a lane that scores 100% on the previous step.
- No password appears in a tracked file or in the branch's history.

Without the passwords file the stage prints `vault: not confirmed (no passwords)` and fails the gate. It is never reported as a pass.
