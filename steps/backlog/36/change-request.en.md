The desk reads the waitlist out loud and wants names, not numbers. Each waitlist entry also gives the member's name and whether their reservation is the ready one.

- `GET /api/tools/{id}/waitlist`: answers 200 with a list of `{member_id, name, ready}`, in queue order. Answers 404 if the tool does not exist.
