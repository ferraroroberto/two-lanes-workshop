New neighbours want to join. Add `POST /api/members` as this contract says.

- `POST /api/members` with `{name, tier}`: answers 201 with `{id}`. Answers 422 if a field is missing or of the wrong type, or if the tier is not `basic` or `supporter`.
- The new member shows in `GET /api/members` and on the page.
