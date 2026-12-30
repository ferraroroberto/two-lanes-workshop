The repair volunteers stick slips of paper on the tools: "the blade jams", "charge it the night before". Let them write those notes in the app.

- `POST /api/tools/{id}/notes` with `{text}`: answers 201 with `{id}`. Answers 404 if the tool does not exist, and 422 if the text is missing, empty or of the wrong type.
- `GET /api/tools/{id}/notes`: answers 200 with a list of `{id, text, written_on}`, the newest first. Answers 404 if the tool does not exist.
- `DELETE /api/tools/{id}/notes/{note_id}`: answers 200, and the note is gone. Answers 404 if the tool does not exist or has no such note.
