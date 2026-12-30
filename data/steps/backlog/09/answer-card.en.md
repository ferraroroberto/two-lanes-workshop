# Answer card, request 9

- A `basic` member may hold 2 active loans, a `plus` member 4. One more gets 409.
- Reservations do not count towards the limit. A member at the limit may still reserve.
- A member at the limit who tries to borrow the tool reserved for them gets 409, and the reservation stays.
- A renewal is not a new loan: it never hits the limit.
