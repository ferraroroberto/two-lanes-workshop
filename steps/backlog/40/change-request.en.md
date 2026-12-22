There is a sheet of paper on the door for everything: "volunteers needed on Saturday", "we have new drill bits". Put those notices on the page until the day they stop being true.

- `POST /api/notices` with `{text, until}`: answers 201 with `{id}`. Answers 422 if a field is missing, the text is empty or `until` is not a date.
- `GET /api/notices`: answers 200 with the notices still in force, each as `{id, text, until}`.
- `DELETE /api/notices/{id}`: answers 200, and the notice is gone. Answers 404 if it does not exist.
- The page shows the notices still in force.
