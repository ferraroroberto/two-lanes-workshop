The library closes on some holidays, and the volunteers cannot remember which. Let the desk keep the list of closed days.

- `GET /api/closed-days`: answers 200 with a list of `{date, reason}`, the earliest date first.
- `POST /api/closed-days` with `{date, reason}`: answers 201. Answers 422 if `date` is not a `YYYY-MM-DD` date or a field is missing, and 409 if that day is already on the list.
- `DELETE /api/closed-days/{date}`: answers 200, and the day leaves the list. Answers 404 if it was not there.
- The page shows the closed days still to come, with their reason.
