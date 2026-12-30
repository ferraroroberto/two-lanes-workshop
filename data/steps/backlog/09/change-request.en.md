Some members keep too many tools at once. A `basic` member may hold 2 active loans and a `plus` member 4. A loan beyond the limit gets 409.

- No new endpoints.
- `POST /api/loans`: answers 409 when the member already holds as many active loans as their tier allows.
