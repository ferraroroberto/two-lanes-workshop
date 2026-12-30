# Answer card, request 12

- `GET /api/tools?status=on_loan` answers 200 with only the tools in that status, in id order; 422 for a word that is not a status.
- The statuses are `available`, `on_loan`, `reserved`, `damaged` and `under_repair`.
- `overdue` is not a status: 422.
- A status no tool is in gives 200 and an empty list.
