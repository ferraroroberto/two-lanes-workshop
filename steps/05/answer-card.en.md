# Answer card, step 5

- `GET /api/members/{id}` answers 200, or 404 if the member does not exist. `active_loans` counts their loans not yet returned.
- A `basic` member may hold 1 active loan and a `plus` member 3. A loan beyond the limit: 409.
- Reservations do not count towards the limit: a member at the limit may reserve. But if the tool reserved for them becomes ready, lending it to them gets 409 and the reservation stays.
- A tool worth more than €100 holds €20 from a `basic` member; one worth exactly €100 does not. A `plus` member never: their deposit is always 0.
- The deposit is released on return, a damaged return too.
- The page also lists every member with their name, tier and deposit held.
