Tools now live on numbered shelves, and some names and values were typed wrong. Every tool gets a `shelf`, and a tool can be edited.

- `GET /api/tools` and `GET /api/tools/{id}` include `shelf`, a text such as `B3`, or null until one is set.
- `PATCH /api/tools/{id}` with any of `{name, value_eur, category, shelf}`: answers 200 with the tool as `GET /api/tools/{id}` gives it. Answers 404 if the tool does not exist, 422 for a wrong type, a negative value or an unknown category, and 409 for a `retired` tool.
- The page shows each tool's shelf in its row.
