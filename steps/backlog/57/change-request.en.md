The circular saw came back without its guard: whoever took it had never used one. An `expert` tool is lent only to a member who has had the safety briefing.

- `POST /api/members/{id}/briefing`: answers 200, and it is noted that the member had the briefing today. Answers 404 if the member does not exist.
- `GET /api/members/{id}` adds `briefed_on`, the date of the briefing, or null if they have not had it.
- `POST /api/loans`: answers 409 when the tool is `expert` and the member has not had the briefing.
