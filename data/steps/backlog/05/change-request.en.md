At the desk, people want to see when each tool comes back. On the page, the row of a tool that is `on_loan` shows its loan's due date as `YYYY-MM-DD`.

- No new endpoints.
- The due date is the one `GET /api/loans/{id}` gives. An overdue row still carries the word `overdue`.
