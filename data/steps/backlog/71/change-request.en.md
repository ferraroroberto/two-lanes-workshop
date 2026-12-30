The repair volunteers would rather look at a tool before it breaks. Every 5 loans, a tool is due a check.

- `GET /api/reports/checks`: answers 200 with a list of `{tool_id, name, loans_since_check}`, one per tool with 5 loans or more since its last check, the one with the most first.
- `POST /api/tools/{id}/checks`: answers 200, the tool is checked and its count starts from zero. Answers 404 if the tool does not exist, and 409 if it is `on_loan` or `retired`.
