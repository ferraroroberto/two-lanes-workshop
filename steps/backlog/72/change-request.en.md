The street party has been called off, and nobody knows how to let go of the projector. Let a member see what they have booked and cancel it.

- `GET /api/members/{id}/bookings`: answers 200 with a list of `{id, tool_id, date}`, the earliest date first. Answers 404 if the member does not exist.
- `DELETE /api/bookings/{id}`: answers 200, and the tool is no longer booked for that date. Answers 404 if it does not exist.
