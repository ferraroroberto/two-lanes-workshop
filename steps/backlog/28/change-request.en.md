Members move away. Add `POST /api/members/{id}/leave`: a member who left stays on record, but can neither borrow nor reserve.

- `POST /api/members/{id}/leave`: answers 200. Answers 404 if the member does not exist, and 409 if they have an active loan or owe fees.
- `GET /api/members` and `GET /api/members/{id}` add `active`: false for a member who left, true for the rest.
- A loan or a reservation for a member who left gets 409.
