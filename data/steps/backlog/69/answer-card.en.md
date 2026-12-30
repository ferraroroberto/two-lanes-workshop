# Answer card, request 69

- Late fees first and purchases after, each group from the oldest to the newest.
- The lines add up to the `total_eur` of `GET /api/members/{id}/fees`. Payments are not lines.
- A loan that was not late has no line. An overdue one that is still open has its fee up to today.
- A member with no charges gets an empty list.
