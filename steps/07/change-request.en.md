Noa says: "the family tent shows as available, but it won't let me take it". Fix it.

- No new endpoints.
- At every moment, the page, `GET /api/tools/{id}` and a request to `POST /api/loans` must agree. With `available`, the loan gets 201 for any member within their limit; with `reserved`, 201 only for the first member in the waitlist and 409 for anyone else; with `on_loan`, `damaged` or `under_repair`, 409.
