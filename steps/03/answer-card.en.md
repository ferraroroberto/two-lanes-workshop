# Answer card, step 3

- `PUT /api/clock` answers 200, and the app's date becomes `today`; 422 if it is not an ISO date. Before the first `PUT`, the date is the computer's.
- The clock may go back, but that is not tested.
- A loan made on day D is due on D+7 and overdue from D+8: €1 for each day past the due date, at most €20 per loan.
- `overdue` is not a status: the tool stays `on_loan`.
- `GET /api/members/{id}/fees` answers 200 with `{total_eur}`, the sum over all their loans, open and returned; it may pass €20. 404 if the member does not exist.
- On return, the fee stays as it was that day. Nobody pays it off.
- Fees block neither borrowing nor reserving.
