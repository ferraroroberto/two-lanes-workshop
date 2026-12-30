# Answer card, request 1

- `GET /api/loans/{id}` answers 200 with `{loan_id, tool_id, member_id, borrowed_on, due_on, returned_on}`; 404 if the loan does not exist.
- `borrowed_on` and `returned_on` are the app's date (the clock) on the day of the loan and of the return.
- `due_on` is `borrowed_on` plus 7 days, as the fees already count it.
- Returned loans are still found, with their `returned_on`.
