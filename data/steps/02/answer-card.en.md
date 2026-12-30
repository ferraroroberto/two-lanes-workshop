# Answer card, step 2

- A reservation that works answers 201, and the member goes to the end of the waitlist. A tool or member that does not exist: 404.
- Only an `on_loan` or `reserved` tool can be reserved. An `available` one gets 409: borrow it instead.
- Reserving a tool you hold on loan: 409. Queueing twice for the same tool: 409, also while your reservation is the ready one.
- `GET /api/tools/{id}/waitlist` answers 200, with an empty list when nobody waits, and 404 if the tool does not exist.
- The waitlist includes the ready reservation, first, until that member borrows the tool.
- A tool returned with a waitlist becomes `reserved` for the first member: they borrow it (201), anyone else gets 409, and borrowing it takes them off the waitlist.
- A reservation cannot be cancelled.
