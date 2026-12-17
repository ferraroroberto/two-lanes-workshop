"""Read the status a lane's page shows for a tool: the table row holding its name.

A heuristic: the contract fixes the row and the status word, not the markup.
"""
from __future__ import annotations

import re
from html.parser import HTMLParser
from typing import Optional

#: Day 1's five, then `retired` from the aged apps' backlog and `lost`, which Day 180 adds.
STATUSES = ("available", "on_loan", "reserved", "damaged", "under_repair", "retired", "lost")
#: The spellings an unguided lane invents, mapped to the contract's word. The Spanish ones
#: are there because both lanes are prompted in Spanish.
SYNONYMS = {
    "borrowed": "on_loan", "loaned": "on_loan", "checked_out": "on_loan", "out": "on_loan",
    "lent": "on_loan", "in_use": "on_loan", "prestado": "on_loan", "prestada": "on_loan",
    "en_préstamo": "on_loan",
    "on_hold": "reserved", "booked": "reserved", "reservado": "reserved", "reservada": "reserved",
    "broken": "damaged", "needs_repair": "damaged", "dañado": "damaged", "dañada": "damaged",
    "roto": "damaged", "rota": "damaged",
    "in_repair": "under_repair", "maintenance": "under_repair", "repairing": "under_repair",
    "in_maintenance": "under_repair", "en_reparación": "under_repair", "en_reparacion": "under_repair",
    "disponible": "available", "in_stock": "available",
}
_TWO_WORDS = ("on loan", "under repair", "checked out", "in repair", "in use", "on hold", "needs repair",
              "in stock", "in maintenance", "en préstamo", "en reparación", "en reparacion")
#: Their words are actions ("Borrow", "Report damaged") or name a form's field, not the tool's status.
_CONTROLS = ("a", "button", "label", "select", "script", "style")


class _Rows(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.rows: list[list[str]] = []
        self._in_row = False
        self._controls = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, Optional[str]]]) -> None:
        if tag == "tr":
            self.rows.append([])
            self._in_row = True
        elif tag in _CONTROLS:
            self._controls += 1

    def handle_endtag(self, tag: str) -> None:
        if tag == "tr":
            self._in_row = False
        elif tag in _CONTROLS and self._controls:
            self._controls -= 1

    def handle_data(self, data: str) -> None:
        if self._in_row and not self._controls and data.strip():
            self.rows[-1].append(data.strip())


def tool_row(html: str, tool_name: str) -> Optional[str]:
    """The text of the tool's row, or None when no row names it."""
    parser = _Rows()
    parser.feed(html)
    for cells in parser.rows:
        text = " ".join(cells)
        if tool_name.lower() in text.lower():
            return text
    return None


def canonical(word: str) -> Optional[str]:
    """The contract's spelling of a status word, or None when it is not one."""
    spelled = word.strip().lower().replace(" ", "_").replace("-", "_")
    spelled = SYNONYMS.get(spelled, spelled)
    return spelled if spelled in STATUSES else None


def row_status(row: str, tool_name: str) -> Optional[str]:
    """The one status the row states; None when it states none, or two different ones."""
    text = row.lower().replace(tool_name.lower(), " ")
    for phrase in _TWO_WORDS:
        text = text.replace(phrase, phrase.replace(" ", "_"))
    found = {status for word in re.findall(r"[^\W\d]+", text) if (status := canonical(word))}
    return found.pop() if len(found) == 1 else None
