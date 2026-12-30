# Answer card, request 11

- `GET /api/tools?q=saw` answers 200 with the tools whose name contains `saw`, ignoring case, in id order.
- No match gives 200 and an empty list.
- An empty `q` lists every tool.
- With `q` and `category`, a tool must match both.
