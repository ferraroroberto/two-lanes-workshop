If a tool is on loan, a member can reserve it and joins its waitlist. When it is returned, it becomes reserved for the first member in the waitlist, and only that person can take it.

- `POST /api/reservations` with `{tool_id, member_id}`: answers 201, and the member joins the end of the tool's waitlist. Answers 404 if the tool or the member does not exist, and 409 if the rules do not allow it.
- `GET /api/tools/{id}/waitlist`: answers 200 with a list of `{member_id}` in queue order, empty when nobody waits. Answers 404 if the tool does not exist.
- A tool returned with a waitlist becomes `reserved` for the first member in it. Only that member can borrow it (201); anyone else gets 409. Borrowing it takes them off the waitlist.
