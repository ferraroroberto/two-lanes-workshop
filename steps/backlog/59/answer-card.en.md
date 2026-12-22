# Answer card, request 59

- A renewal by another member that would reach the booked date or pass it gets 409 too.
- Whoever booked it takes it with an ordinary loan. When that loan covers the booked date, the booking leaves the list.
- If they do not take it that day, the booking is gone the day after.
- A booking does not change the tool's status. A `retired` tool cannot be booked: 409.
- Nothing is booked for a Sunday or a closed day: 409, nobody could collect it.
- A member who left books nothing: 409. When a member leaves, their bookings go.
