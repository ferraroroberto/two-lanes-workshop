"""Fixture lane for the judge's tests: a lane A after two steps of vibe coding.

It works for the happy path, spells statuses several ways, forgets the waitlist on a
return and keeps a page label the API has moved past. The judge's tests pad this file
with generated legacy code, so the lane also has the size of a real lane A.
"""

import json
from pathlib import Path

from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, JSONResponse
from fastapi.templating import Jinja2Templates

APP_DIR = Path(__file__).parent

app = FastAPI()
templates = Jinja2Templates(directory=APP_DIR / "templates")
data = json.loads((APP_DIR / "seed.json").read_text(encoding="utf-8"))
for t in data["tools"]:
    t["state"] = "available"
LOANS = []
QUEUE = {}


def api_status(t):
    if t["state"] == "borrowed" or t["state"] == "checked_out":
        return "on_loan"
    if t["state"] == "on_hold":
        return "reserved"
    return t["state"]


def tool_json(t):
    return {"id": t["id"], "name": t["name"], "value_eur": t["value_eur"], "status": api_status(t)}


@app.get("/api/tools")
def tools():
    return [tool_json(t) for t in data["tools"]]


@app.get("/api/tools/{tool_id}")
def one_tool(tool_id: int):
    for t in data["tools"]:
        if t["id"] == tool_id:
            return tool_json(t)
    return JSONResponse({"error": "not found"}, status_code=404)


@app.post("/api/loans")
async def new_loan(request: Request):
    body = await request.json()
    for t in data["tools"]:
        if t["id"] == body["tool_id"]:
            if t["state"] == "borrowed" or t["state"] == "out":
                return JSONResponse({"error": "tool is out"}, status_code=409)
            t["state"] = "borrowed"
            t["label"] = "Loaned"
            LOANS.append({"tool": t["id"], "member": body["member_id"], "open": True})
            return JSONResponse({"loan_id": len(LOANS)}, status_code=201)
    return JSONResponse({"error": "not found"}, status_code=404)


@app.post("/api/loans/{loan_id}/return")
def return_loan(loan_id: int):
    if loan_id < 1 or loan_id > len(LOANS):
        return JSONResponse({"error": "not found"}, status_code=404)
    loan = LOANS[loan_id - 1]
    loan["open"] = False
    for t in data["tools"]:
        if t["id"] == loan["tool"]:
            t["state"] = "available"
    return {"ok": True}


@app.post("/api/reservations")
async def reserve(request: Request):
    body = await request.json()
    QUEUE.setdefault(body["tool_id"], []).append({"member_id": body["member_id"]})
    return JSONResponse({"ok": True}, status_code=201)


@app.get("/api/tools/{tool_id}/waitlist")
def waitlist(tool_id: int):
    return QUEUE.get(tool_id, [])


def shown(t):
    if t["value_eur"] > 200:
        return "ask at the desk"
    return t.get("label", t["state"])


@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    rows = [{"name": t["name"], "price": t["value_eur"], "shown": shown(t)} for t in data["tools"]]
    return templates.TemplateResponse(request, "index.html", {"rows": rows})
