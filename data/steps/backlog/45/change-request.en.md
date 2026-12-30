Noa wants to start supporting the library, and today the only way is to sign up again. Let a member change tier.

- `PUT /api/members/{id}/tier` with `{tier}`: answers 200, and the member moves to that tier. Answers 404 if the member does not exist, 422 if the tier is not `basic` or `supporter`, and 409 if the member has left.
