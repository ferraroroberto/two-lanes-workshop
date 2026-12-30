The repair volunteers want to know who had a tool before it broke. Add `GET /api/tools/{id}/history` as this contract says.

- `GET /api/tools/{id}/history`: answers 200 with a list of `{loan_id, member_id, borrowed_on, returned_on}`, one per loan of the tool, the oldest first. Answers 404 if the tool does not exist.
