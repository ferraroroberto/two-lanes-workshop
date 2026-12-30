Members ask for one more week. Add `POST /api/loans/{id}/renew` as this contract says.

- `POST /api/loans/{id}/renew`: answers 200 with `{due_on}`, the loan's due date moved 7 days later. Answers 404 if the loan does not exist, and 409 if it was returned, if it was already renewed once, or if someone is waiting for the tool.
