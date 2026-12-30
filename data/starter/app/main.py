"""Community tool library: the tools, as a page and as a JSON API."""

import argparse
import json
import os
from pathlib import Path

import uvicorn
from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse, Response
from fastapi.templating import Jinja2Templates

APP_DIR = Path(__file__).parent

# request-budget-exempt: a small local app with nothing polling it, so no request timing.
app = FastAPI(title="Tool Library")
templates = Jinja2Templates(directory=APP_DIR / "templates")

# Sent on every response so no other site can frame the page and no browser guesses a content type.
SECURITY_HEADERS = {
    "X-Frame-Options": "DENY",
    "X-Content-Type-Options": "nosniff",
    "Referrer-Policy": "no-referrer",
}


@app.middleware("http")
async def add_security_headers(request: Request, call_next) -> Response:
    response = await call_next(request)
    response.headers.update(SECURITY_HEADERS)
    return response

# Held in memory only, so every start begins from the same data.
store = json.loads((APP_DIR / "seed.json").read_text(encoding="utf-8"))


def find_tool(tool_id: int) -> dict:
    for tool in store["tools"]:
        if tool["id"] == tool_id:
            return tool
    raise HTTPException(status_code=404, detail="Unknown tool")


@app.get("/api/tools")
def list_tools() -> list[dict]:
    return store["tools"]


@app.get("/api/tools/{tool_id}")
def get_tool(tool_id: int) -> dict:
    return find_tool(tool_id)


@app.get("/", response_class=HTMLResponse)
def page(request: Request) -> HTMLResponse:
    return templates.TemplateResponse(request, "index.html", {"tools": store["tools"]})


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the tool library.")
    # argparse converts a string default too, so a bad APP_PORT is reported like a bad --port.
    parser.add_argument("--port", type=int, default=os.environ.get("APP_PORT", "8765"))
    uvicorn.run(app, host="127.0.0.1", port=parser.parse_args().port)


if __name__ == "__main__":
    main()
