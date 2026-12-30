# Answer card, request 7

- `GET /api/members` answers 200 with every member as `{id, name, tier}`, in id order.
- `GET /api/members/{id}` answers 200 with `{id, name, tier, active_loans}`; 404 if the member does not exist.
- `active_loans` is the number of the member's loans not yet returned.
- `tier` is `basic` or `plus`, as in the seed data.
