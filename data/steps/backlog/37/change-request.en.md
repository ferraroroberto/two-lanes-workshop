The phone volunteer keeps the numbers on a slip of paper. Let the desk keep each member's phone and email.

- `PATCH /api/members/{id}` with any of `{name, phone, email}`: answers 200 with the member as `GET /api/members/{id}` gives it. Answers 404 if the member does not exist, and 422 if a field is of the wrong type.
- `GET /api/members/{id}` includes `phone` and `email`, two texts, or null until they are filled in.
- The member's page shows both.
