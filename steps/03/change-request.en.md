Loans fall due after 7 days. Add a test clock (`PUT /api/clock`), mark overdue loans on the page, and charge fees of €1 a day, at most €20 per loan.

- `PUT /api/clock` with `{today}` as `YYYY-MM-DD`: answers 200, and the app's date becomes `today`. Answers 422 if it is not an ISO date.
- `GET /api/members/{id}/fees`: answers 200 with `{total_eur}`. Answers 404 if the member does not exist.
- A loan made on day D is due on day D+7 and overdue from day D+8. It costs €1 for each day past the due date, at most €20 per loan.
- On the page, the row of a tool with an overdue loan carries the word `overdue`.
