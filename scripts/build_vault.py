"""Facilitator only: seal the vault from `facilitator/source/`, or check the one that is committed.

    python -m scripts.build_vault                  build, check, and only then replace data/vault/
    python -m scripts.build_vault --check          check the committed zips (the gate's vault stage)
    python -m scripts.build_vault --new-passwords  write facilitator/passwords.env once

Passwords come from that git-ignored file, never from an argument, and are never printed.
Exit 0 passes, 1 fails, 3 is "not confirmed" (no passwords here, or something that could not run).
"""
from __future__ import annotations

import argparse
import logging
import sys
import tempfile
from pathlib import Path
from typing import Optional

from scripts import vault_check
from scripts import vault_material as material
from src.workshop.shop import CLONE_ROOT, EXIT_NOT_CONFIRMED, WorkshopError

log = logging.getLogger("workshop")


def check(clone: Path) -> int:
    path = material.passwords_file(clone)
    if path is None:
        log.warning("vault: not confirmed (no passwords)")
        return EXIT_NOT_CONFIRMED
    report = vault_check.Report()
    passwords = material.read_passwords(path)
    vault_check.check_no_password_committed(clone, passwords, report)
    checked = vault_check.check_vault(clone, clone, passwords)
    report.failed += checked.failed
    report.not_confirmed += checked.not_confirmed
    return _verdict(report)


def build(clone: Path) -> int:
    path = material.passwords_file(clone)
    if path is None:
        raise WorkshopError("no passwords file. Write one with --new-passwords, or point "
                            f"{material.PASSWORDS_VAR} at yours.")
    source = clone / "facilitator" / "source"
    if not source.is_dir():
        raise WorkshopError(f"{source} is missing. It is inside data/vault/{material.SOLUTIONS_ZIP}.")
    passwords = material.read_passwords(path)
    zips = material.contents(material.read_tree(source), clone)
    with tempfile.TemporaryDirectory(prefix="vault-build-", ignore_cleanup_errors=True) as temp:
        built = Path(temp) / "data" / "vault"
        # runtime-write-exempt: a temporary folder, until every zip has been checked
        built.mkdir(parents=True)
        for name, files in zips.items():
            material.seal(built / name, files, passwords[material.password_key(name)])
        report = vault_check.check_vault(Path(temp), clone, passwords)
        code = _verdict(report)
        if code:
            log.error("❌ data/vault/ was not touched")
            return code
        for name in material.zip_names():
            # runtime-write-exempt: the facilitator's build of the committed zips, asked for by name
            (clone / "data" / "vault" / name).write_bytes((built / name).read_bytes())
    log.info("✅ %d zips written to data/vault/. Commit them; never the source or the passwords.", len(zips))
    return 0


def _verdict(report: vault_check.Report) -> int:
    code = report.exit_code
    if code == 0:
        log.info("✅ vault: every zip opens, every checkpoint and rescue scores 100%")
    else:
        log.error("❌ vault: %d failed, %d not confirmed", len(report.failed), len(report.not_confirmed))
    return code


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="Build or check the workshop vault.")
    action = parser.add_mutually_exclusive_group()
    action.add_argument("--check", action="store_true", help="check the committed zips, change nothing")
    action.add_argument("--new-passwords", action="store_true", help="write facilitator/passwords.env once")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8", errors="replace")
    logging.basicConfig(level=logging.INFO, format="%(message)s", stream=sys.stdout, force=True)
    try:
        if args.new_passwords:
            target = CLONE_ROOT / "facilitator" / "passwords.env"
            material.new_passwords(target)
            # security-exempt: logs the path of the passwords file, never a password
            log.info("✅ new passwords written to %s. Open it to read them; keep a copy safe.", target)
            return 0
        return check(CLONE_ROOT) if args.check else build(CLONE_ROOT)
    except WorkshopError as exc:
        log.error("❌ vault: %s", exc)
        return 1


if __name__ == "__main__":
    sys.exit(main())
