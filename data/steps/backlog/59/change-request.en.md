Iker needs the projector for the street party and wants to be sure it is here that day. Let a member book a tool for a date.

- `POST /api/bookings` with `{tool_id, member_id, date}`: answers 201 with `{id}`. Answers 404 if the tool or the member does not exist, 422 if a field is missing or `date` is not a date, and 409 if the date is not after today or the tool has another booking 7 days away or less.
- `GET /api/tools/{id}/bookings`: answers 200 with a list of `{id, member_id, date}`, the earliest date first. Answers 404 if the tool does not exist.
- `POST /api/loans`: answers 409 when the loan to another member would fall due on the booked date or later.
