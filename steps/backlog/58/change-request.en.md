Members ask us for tools we do not have, and we forget. Let them suggest tools and back other people's suggestions.

- `POST /api/suggestions` with `{member_id, name}`: answers 201 with `{id}`. Answers 404 if the member does not exist, and 422 if a field is missing, the name is empty or of the wrong type.
- `POST /api/suggestions/{id}/votes` with `{member_id}`: answers 201, and the suggestion gains a vote. Answers 404 if the suggestion or the member does not exist, and 409 if that member had already voted for it.
- `GET /api/suggestions`: answers 200 with a list of `{id, name, votes}`, the one with the most votes first.
