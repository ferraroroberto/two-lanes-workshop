Members who support us say one renewal is not enough to finish a long job. From today, a `supporter` member may renew a loan twice.

- No new endpoints.
- `POST /api/loans/{id}/renew`: answers 409 on a `supporter` member's third renewal. A `basic` member still has one.
