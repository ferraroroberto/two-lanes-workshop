"""Remote-control security contract for this repo: which of the three controls it has a surface for.

The workshop's only web page is the starter app, a read-only tool library whose routes are plain
GETs. The judge and the dry run call a lane's own app on loopback, or a facilitator-configured
model endpoint; none of them fetches an address a request, a payload or a stored setting names.
Each control below therefore carries a reasoned exempt marker, and the test at the bottom fails
the day a surface appears that would need the real check from `fleet_ratchets.security_contract`.
"""

from __future__ import annotations

import ast
from pathlib import Path

STARTER_APP = Path(__file__).resolve().parents[3] / "data" / "starter" / "app"

# security-contract-exempt: redirect: no code path fetches a URL that a request, a payload or a stored setting names; the lane client only calls the loopback app it started, and the answer picker calls one endpoint fixed by the facilitator's environment.
# security-contract-exempt: replay: the starter serves no webhook or other state-changing route, so there is no signed delivery to replay.
# glossary-exempt: the security ratchet fixes the control's name, which is also the word the next line must use
# security-contract-exempt: ticket: the starter opens no WebSocket and mints nothing for one use.

# Route decorators that change state or hold a connection open; the starter has none of them.
_WRITE_DECORATORS = {"post", "put", "patch", "delete", "websocket", "api_route", "route", "websocket_route"}


def _route_decorators(source: str) -> set[str]:
    """The names of the `@app.<name>(...)` decorators in `source`."""
    found: set[str] = set()
    for node in ast.walk(ast.parse(source)):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            for decorator in node.decorator_list:
                call = decorator.func if isinstance(decorator, ast.Call) else decorator
                if isinstance(call, ast.Attribute):
                    found.add(call.attr)
    return found


def test_the_starter_has_no_surface_that_needs_a_contract_check() -> None:
    sources = sorted(STARTER_APP.glob("*.py"))
    assert sources, "no starter source found: the exemptions above are not confirmed"
    decorators = set().union(*(_route_decorators(path.read_text(encoding="utf-8")) for path in sources))
    assert "get" in decorators, "the starter declares no GET route: the scan is not reading its routes"
    assert not decorators & _WRITE_DECORATORS, (
        f"the starter now declares {sorted(decorators & _WRITE_DECORATORS)}: replace the matching "
        "security-contract-exempt marker with the real check from fleet_ratchets.security_contract"
    )
