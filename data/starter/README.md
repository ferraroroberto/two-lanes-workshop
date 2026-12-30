# Tool Library

A small web app for a community tool library. It shows the tools the library owns, what each one is worth and its status, both as a page and as JSON under `/api/tools`. All the data is invented. It is read from `app/seed.json` and held in memory, so every restart begins from the same state.

Install `requirements.txt`, start the app with `run.bat` and open http://127.0.0.1:8765/. To use another port, pass `--port 9000` or set `APP_PORT`. The tests run with `python -m pytest`.
