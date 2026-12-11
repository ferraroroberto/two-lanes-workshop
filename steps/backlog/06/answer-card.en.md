# Answer card, request 6

- `POST /api/loans/{id}/renew` answers 200 with the new `{due_on}`: the current due date plus 7 days. 404 for an unknown loan; 409 if returned, already renewed or the tool has a waitlist.
- An overdue loan cannot be renewed: 409.
- Renewing on the due date itself is allowed.
- After a renewal, `GET /api/loans/{id}`, the page and the fees all use the new due date.
