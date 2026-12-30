# Project Instructions

Canonical instructions for AI coding agents in this repo; `AGENTS.md` points here. Universal workflow rules live in the user-level instructions, not here.

## This repository

A hands-on workshop run from a participant's clone: a starter app, per-step material, a CLI behind `.bat` wrappers, a judge and an encrypted vault. The repo is public: no machine paths, hostnames or real people, and nothing about where or for whom the workshop is run. The people in the app are invented.

- **Gate:** `& .\scripts\verify-before-ship.ps1`. Ship only on `GATE-RESULT: PASS`.
- **Public text stays general.** Every issue, PR, commit message and file describes a general community workshop (participants on their own laptops, a network proxy, a global git hook), never where or for whom it is run. `tests/unit/repo/test_public_text.py` holds the word list and enforces it on the tree.
- **Never commit a vault password**, and never write one in an issue or a PR.
- **Lanes live outside the clone**, so neither workshop lane's agent can see the vault. No code creates one inside the repo.
- Anything a check cannot establish is reported as `not confirmed` or `unknown`, never as a pass.

## Where code goes

- Read `docs/layout.md` first; it is the source of truth for paths.
- Before naming anything, read `docs/fleet-glossary.md` and `GLOSSARY.md`.
- A new root folder or root file is declared in `.fleet.toml` and in `docs/layout.md`. A declared one that is not yet in `.ratchets/structure.json` is recorded by the PR that adds it, with `python -m fleet_ratchets.structure_ratchet --update-baseline --allow-additions`.

## Gate stages

Each `.fleet.toml` ratchet table is one stage; a count may only go down against its `.ratchets/` baseline. Exit 3 is "not confirmed", a failure. Read a ratchet's doc before changing what it measures or clearing a hit, and never raise a baseline to get green without saying so.

- `docs/ratchets/code/static-ratchet.md`
- `docs/ratchets/code/comment-ratchet.md`
- `docs/ratchets/writing/docs-ratchet.md`
- `docs/ratchets/code/structure-ratchet.md`
- `docs/ratchets/writing/instruction-ratchet.md`
- `docs/ratchets/writing/doc-refs-ratchet.md`
- `docs/ratchets/code/dead-code-ratchet.md`
- `docs/ratchets/code/conventions-ratchet.md`
- `docs/ratchets/safety/runtime-write-ratchet.md`
- `docs/ratchets/web/request-budget-ratchet.md`
- `docs/ratchets/safety/personal-data-ratchet.md`
- `docs/ratchets/writing/glossary-ratchet.md`
- `docs/ratchets/machine/port-host-ratchet.md`
- `docs/ratchets/machine/clean-tree-ratchet.md`

`fleet_ratchets.run_ratchets` runs these, then `pytest`; the gate adds the starter's own tests (`data/starter/tests`), the deck freshness check, the vault check and `ruff`. A change that makes the workshop prove more about itself adds a test or a gate stage.

Vendored files (the `[vendored]` table in `.fleet.toml`) are never edited in this repo.

## CI expectations

No workflow runs in this repo. The local gate is the contract.

## UX surface

- design spec applies: no        # the only web page is the workshop's own teaching app

## Internal architecture

`docs/architecture.mmd` is a hand-written Mermaid diagram of the parts and how they connect. Update it in the same PR as any material structural change.
