The list is getting long. Let people search tools by name.

- `GET /api/tools?q=<text>`: answers 200 with the tools whose name contains the text, ignoring case.
- `q` and `category` can be used together: a tool must match both.
