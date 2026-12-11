The desk needs the members at hand. Add `GET /api/members` and `GET /api/members/{id}` as this contract says, and list the members on the page.

- `GET /api/members`: answers 200 with a list of `{id, name, tier}`.
- `GET /api/members/{id}`: answers 200 with `{id, name, tier, active_loans}`. Answers 404 if the member does not exist.
- The page lists every member with their name and tier.
