# Answer card, request 30

- "Today or tomorrow" is by the app's clock. On a tie, by `loan_id`.
- Overdue loans are not in this list: they are in the overdue report.
- The due date is the one `GET /api/loans/{id}` gives, renewals and Sundays included.
