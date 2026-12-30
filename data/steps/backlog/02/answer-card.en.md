# Answer card, request 2

- `GET /api/members/{id}/loans` answers 200 with the member's loans, open and returned; 404 if the member does not exist.
- Order: oldest loan first, by `loan_id`.
- A member with no loans gets an empty list.
