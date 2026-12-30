At the desk, volunteers want everything about one member on one screen. Add a page at `GET /members/{id}`.

- `GET /members/{id}`: answers 200 with an HTML page showing the member's name and tier, one row per open loan with the tool's name and its due date, and what the member owes. Answers 404 if the member does not exist.
- The main page links each member to their page.
