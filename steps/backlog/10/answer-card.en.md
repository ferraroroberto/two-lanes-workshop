# Answer card, request 10

- A `basic` member borrowing a tool worth more than €100 leaves €20; it comes back on return. `GET /api/members/{id}` shows it as `deposit_held_eur`.
- A tool worth exactly €100 holds no deposit.
- A `plus` member never leaves a deposit: always 0.
- Two such loans at once hold €40.
- A damaged return releases the deposit all the same.
