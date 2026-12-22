# Answer card, request 55

- What is bought is added to `total_eur` in `GET /api/members/{id}/fees` and paid like the rest.
- It counts towards the €10 limit too: a member who owes more, for fees or for supplies, cannot borrow.
- A member who owes money may still buy supplies. A member who left cannot: 409.
- A supply that has run out stays on the list with `stock` 0. They are listed by `id`.
