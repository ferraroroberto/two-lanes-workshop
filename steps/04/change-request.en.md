On return, a tool can be marked as damaged. It goes to repair and is available again when the repair is done, or reserved if there is a waitlist. While it is damaged or under repair, it can be neither borrowed nor reserved.

- `POST /api/tools/{id}/damage`: answers 200, and an `available` or `reserved` tool becomes `damaged`.
- `POST /api/tools/{id}/repair-start`: answers 200, and a `damaged` tool becomes `under_repair`.
- `POST /api/tools/{id}/repair-done`: answers 200, and an `under_repair` tool becomes `available`, or `reserved` when the waitlist is not empty.
- These three answer 404 if the tool does not exist, and 409 from any other status.
- `POST /api/loans/{id}/return` accepts `{damaged}`: with `damaged: true`, the returned tool becomes `damaged`.
- While a tool is `damaged` or `under_repair`, a loan or a new reservation gets 409.
