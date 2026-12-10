# Answer card, step 7

- Noa's case: reserve, let the reservation expire, damage, repair. After it, and at any other moment, the page, `GET /api/tools/{id}` and a loan agree.
- With `available`, a loan gets 201 for any member within their limit.
- With `reserved`, 201 only for the first member in the waitlist (within their limit), and 409 for anyone else.
- With `on_loan`, `damaged` or `under_repair`, 409.
