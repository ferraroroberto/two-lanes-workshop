"""Fixture aged lane: the starter grown to hold a loan period in four places, for the Day 180 judge test."""

import argparse
import json
import os
from datetime import date, timedelta
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates

APP_DIR = Path(__file__).parent
START = date(2041, 3, 1)
MEMBERS = [{"id": 1, "name": "Noa"}, {"id": 2, "name": "Iker"}]

# request-budget-exempt: a test fixture app with nothing polling it.
app = FastAPI(title="Tool Library")
templates = Jinja2Templates(directory=APP_DIR / "templates")
store = json.loads((APP_DIR / "seed.json").read_text(encoding="utf-8"))


def find_tool(tool_id: int) -> dict:
    for tool in store["tools"]:
        if tool["id"] == tool_id:
            return tool
    raise HTTPException(status_code=404, detail="Unknown tool")


def due_on(start: date) -> date:
    return start + timedelta(days=7)


def renewed_until(due: date) -> date:
    return due + timedelta(days=7)


def overdue_from(start: date) -> date:
    return start + timedelta(days=7)


def reminder_window() -> timedelta:
    return timedelta(days=7)


@app.get("/api/tools")
def list_tools() -> list[dict]:
    return store["tools"]


@app.get("/api/tools/{tool_id}")
def get_tool(tool_id: int) -> dict:
    return find_tool(tool_id)


@app.get("/api/members")
def list_members() -> list[dict]:
    return MEMBERS


@app.get("/api/loan-period")
def loan_period() -> dict:
    due = due_on(START)
    return {"loan": (due - START).days, "renewal": (renewed_until(due) - due).days,
            "overdue": (overdue_from(START) - START).days, "reminder": reminder_window().days}


@app.get("/", response_class=HTMLResponse)
def page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html", {"tools": store["tools"]})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the tool library.")
    parser.add_argument("--port", type=int, default=os.environ.get("APP_PORT", "8765"))
    uvicorn.run(app, host="127.0.0.1", port=parser.parse_args().port)


if __name__ == "__main__":
    main()
