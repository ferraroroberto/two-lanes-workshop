"""Fixture lane for the judge's tests: a tidy tool library through step 2."""

import json
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel

APP_DIR = Path(__file__).parent
AVAILABLE, ON_LOAN, RESERVED = "available", "on_loan", "reserved"

app = FastAPI(title="Tool Library")
templates = Jinja2Templates(directory=APP_DIR / "templates")
store = json.loads((APP_DIR / "seed.json").read_text(encoding="utf-8"))
loans: dict[int, dict] = {}
waitlists: dict[int, list[int]] = {}


class Pair(BaseModel):
    tool_id: int
    member_id: int


def find_tool(tool_id: int) -> dict:
    for tool in store["tools"]:
        if tool["id"] == tool_id:
            return tool
    raise HTTPException(status_code=404, detail="Unknown tool")


def check_member(member_id: int) -> None:
    if all(member["id"] != member_id for member in store["members"]):
        raise HTTPException(status_code=404, detail="Unknown member")


@app.get("/api/tools")
def list_tools() -> list[dict]:
    return store["tools"]


@app.get("/api/tools/{tool_id}")
def get_tool(tool_id: int) -> dict:
    return find_tool(tool_id)


@app.post("/api/loans", status_code=201)
def borrow(pair: Pair) -> dict:
    tool = find_tool(pair.tool_id)
    check_member(pair.member_id)
    queue = waitlists.get(tool["id"], [])
    first_in_line = tool["status"] == RESERVED and queue and queue[0] == pair.member_id
    if tool["status"] != AVAILABLE and not first_in_line:
        raise HTTPException(status_code=409, detail="Not available")
    if first_in_line:
        queue.pop(0)
    loan_id = len(loans) + 1
    loans[loan_id] = {"tool_id": tool["id"], "member_id": pair.member_id, "returned": False}
    tool["status"] = ON_LOAN
    return {"loan_id": loan_id}


@app.post("/api/loans/{loan_id}/return")
def give_back(loan_id: int) -> dict:
    loan = loans.get(loan_id)
    if loan is None:
        raise HTTPException(status_code=404, detail="Unknown loan")
    if loan["returned"]:
        raise HTTPException(status_code=409, detail="Already returned")
    loan["returned"] = True
    tool = find_tool(loan["tool_id"])
    tool["status"] = RESERVED if waitlists.get(tool["id"]) else AVAILABLE
    return {}


@app.post("/api/reservations", status_code=201)
def reserve(pair: Pair) -> dict:
    tool = find_tool(pair.tool_id)
    check_member(pair.member_id)
    queue = waitlists.setdefault(tool["id"], [])
    if tool["status"] not in (ON_LOAN, RESERVED) or pair.member_id in queue:
        raise HTTPException(status_code=409, detail="Cannot reserve")
    queue.append(pair.member_id)
    return {}


@app.get("/api/tools/{tool_id}/waitlist")
def waitlist(tool_id: int) -> list[dict]:
    find_tool(tool_id)
    return [{"member_id": member_id} for member_id in waitlists.get(tool_id, [])]


@app.get("/", response_class=HTMLResponse)
def page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html", {"tools": store["tools"]})
