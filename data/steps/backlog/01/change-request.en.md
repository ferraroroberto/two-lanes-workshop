The desk volunteers need to see when a loan is due. Add `GET /api/loans/{id}` as this contract says.

- `GET /api/loans/{id}`: answers 200 with `{loan_id, tool_id, member_id, borrowed_on, due_on, returned_on}`, the dates as `YYYY-MM-DD` and `returned_on` null while the loan is open. Answers 404 if the loan does not exist.
