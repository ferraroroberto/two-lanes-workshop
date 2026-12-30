Members must be able to borrow a tool and return it. Add `POST /api/loans` and `POST /api/loans/{id}/return` as this contract says. The page must show each tool's status and a button to borrow and to return.

- `POST /api/loans` with `{tool_id, member_id}`: answers 201 with `{loan_id}`, and the tool becomes `on_loan`. Answers 404 if the tool or the member does not exist, and 409 if the tool is not available.
- `POST /api/loans/{id}/return`: answers 200, and the tool is `available` again. Answers 404 if the loan does not exist, and 409 if it was already returned.
- A malformed request (a missing field or a wrong type) gets 422. When more than one error applies, 422 comes first, then 404, then 409. A refused request changes nothing.
