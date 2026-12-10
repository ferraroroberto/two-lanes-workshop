# Answer card, step 6

- The 48 hours are measured on the app's clock: if the tool frees up on day D, that member can take it on D or D+1; from D+2 their reservation has expired.
- An expired reservation leaves the waitlist and the next one becomes ready. When nobody is left, the tool becomes `available`.
- The next member's time starts on the day the previous reservation expired, not the day someone looked. If the clock jumps from D to D+4: the first expired on D+2, the second on D+4, and the third is ready.
- A new `plus` member does not overtake a ready reservation: it keeps first place until it is borrowed or expires. The plus-before-basic order applies to those still waiting.
- If the tool is damaged while a reservation is ready, it keeps first place, no time runs during damage and repair, and its 48 hours start again on the `repair-done` day.
- A member whose reservation expired may reserve again, at the back of their tier.
- Expiry shows on every read and action: the tool, the page, the waitlist and a loan request.
