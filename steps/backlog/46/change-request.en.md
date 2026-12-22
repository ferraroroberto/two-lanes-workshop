People who come for the tent always forget the stove. Let the desk group tools into kits.

- `POST /api/kits` with `{name, tool_ids}`: answers 201 with `{id}`. Answers 422 if a field is missing, of the wrong type or there are fewer than two tools, and 404 if one of them does not exist.
- `GET /api/kits`: answers 200 with a list of `{id, name, tool_ids, available}`; `available` is true when every one of its tools is `available`.
- `DELETE /api/kits/{id}`: answers 200, and the kit is gone; its tools stay. Answers 404 if it does not exist.
