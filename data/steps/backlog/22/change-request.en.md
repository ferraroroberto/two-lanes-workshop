Members want to pay what they owe at the desk. Add `POST /api/members/{id}/payments`, and show what is still owed.

- `POST /api/members/{id}/payments` with `{amount_eur}`: answers 201. Answers 404 if the member does not exist, 422 if the amount is not a whole number above 0, and 409 if it is more than the member owes.
- `GET /api/members/{id}/fees` answers `{total_eur, paid_eur, owed_eur}`: what the member was charged, what they paid and the difference.
