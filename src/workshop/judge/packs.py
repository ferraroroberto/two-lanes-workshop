"""Which step is judged, and the contract tests for it: step 0's ship in the clone, the rest in the vault.

A pack is flat: `step_NN_<topic>.py` files of ordinary pytest tests (docs/judge.md). A Day 180
pack adds the aging factory's hidden suite, `backlog_NN_<topic>.py`, and its places record.
"""
from __future__ import annotations

from pathlib import Path, PurePosixPath

from src.workshop.shop import Workshop, WorkshopError
from src.workshop.vault import Ask, ask_password, unlock

FINAL = "final"
LAST_STEP = 7
STEP0 = Path(__file__).parent / "step0"
#: A Day 180 pack's record of where each step's rule lives in each aged lane (maintenance.py).
PLACES_FILE = "places.json"


def parse_step(text: str) -> str:
    """The step as the judge names it: '0' to '7', or 'final'."""
    label = text.strip().lower()
    if label == FINAL or (label.isdecimal() and 0 <= int(label) <= LAST_STEP):
        return label if label == FINAL else str(int(label))
    raise WorkshopError(f"the step must be 0 to {LAST_STEP}, or 'final'; got {text!r}.")


def step_number(label: str) -> int:
    """How far the contract goes: the final run covers every step."""
    return LAST_STEP if label == FINAL else int(label)


def _is_test_file(name: str) -> bool:
    return name.startswith(("step_", "backlog_")) and name.endswith(".py")


def load_pack(shop: Workshop, label: str, *, ask: Ask = ask_password) -> dict[str, bytes]:
    """Step 0's tests plus the step's judge pack, by file name."""
    files = {path.name: path.read_bytes() for path in sorted(STEP0.iterdir()) if _is_test_file(path.name)}
    if label == "0":
        return files
    step = step_number(label)
    if label == FINAL:
        zip_name, prompt, same = "judge-final.zip", "Password from the final slide: ", ()
    else:
        # The next step's rescue is sealed with this slide's password too.
        zip_name, prompt = f"judge-{step:02d}.zip", f"Password from the step {step} slide: "
        same = (f"rescue-{step + 1:02d}.zip",) if step < LAST_STEP else ()
    pack = unlock(shop.clone / "vault" / zip_name, shop.keys, prompt=prompt, ask=ask, same_password_as=same)
    # Only the file name is kept, so nothing in a zip can choose where it is written.
    tests = {PurePosixPath(name).name: data for name, data in pack.items() if _is_test_file(PurePosixPath(name).name)}
    for name, data in pack.items():
        if PurePosixPath(name).name == PLACES_FILE:
            tests[PLACES_FILE] = data
    if not tests:
        raise WorkshopError(f"{zip_name} holds no contract tests. Try `git pull`.")
    return {**files, **tests}
