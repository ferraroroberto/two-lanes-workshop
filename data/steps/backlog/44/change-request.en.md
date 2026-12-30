Some people take a tool home and then do not dare switch it on. Every tool gets a `level`, one of `easy`, `medium` and `expert`, so people know what they are taking.

- `GET /api/tools` and `GET /api/tools/{id}` include `level`. Every tool starts at `easy`.
- `PATCH /api/tools/{id}` also takes `level`: answers 422 for any other word.
- `GET /api/tools?level=<level>`: answers 200 with only the tools of that level. Answers 422 for any other word.
- The page shows each tool's level in its row.
