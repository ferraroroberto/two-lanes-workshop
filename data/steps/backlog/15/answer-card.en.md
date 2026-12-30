# Answer card, request 15

- `GET /api/reports/overdue` lists the open overdue loans, the most days overdue first; on a tie, by `loan_id`.
- `days_overdue` is the days since the due date: 1 on the day after it.
- A loan due today is not overdue yet.
- Returned loans never appear.
- An empty report is 200 and an empty list.
