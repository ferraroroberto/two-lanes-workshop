The treasurer asks what each repair costs, and nobody knows. Keep it on record.

- `POST /api/tools/{id}/repair-done` accepts `{cost_eur}`, a whole number from 0 up. Answers 422 for anything else.
- `GET /api/tools/{id}/repairs`: answers 200 with a list of `{started_on, done_on, cost_eur}`, one per repair of the tool, the oldest first. Answers 404 if the tool does not exist.
