# Answer card, request 18

- A tool that frees up on day D is kept for the first member on D and D+1; from D+2 the reservation has expired.
- The next member's 48 hours start the day the previous reservation expired, not the day someone looked. If the clock jumps from D to D+4, the first expired on D+2, the second on D+4, and the third is ready.
- Damage while a reservation is ready: it keeps first place, no time runs during damage and repair, and its 48 hours start again on the `repair-done` day.
- A member whose reservation expired may reserve again, at the back.
- Expiry shows on every read and action: the tool, the page, the waitlist and a loan request.
