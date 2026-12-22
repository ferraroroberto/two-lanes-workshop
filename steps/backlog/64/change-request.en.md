Every month the board asks for the same numbers, and someone works them out by hand. Add `GET /api/reports/month` as this contract says.

- `GET /api/reports/month?month=<YYYY-MM>`: answers 200 with `{loans, returns, new_members, donations_eur}`: the loans made that month, the returns, the members who signed up and what came in as donations. Answers 422 if `month` is missing or is not a month.
