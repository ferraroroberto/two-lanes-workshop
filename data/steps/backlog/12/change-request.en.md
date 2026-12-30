The desk wants to see what is out and what is broken. Let the tool list be filtered by status.

- `GET /api/tools?status=<status>`: answers 200 with only the tools in that status. Answers 422 for a word that is not a status.
- `status` can be used together with `q` and `category`.
