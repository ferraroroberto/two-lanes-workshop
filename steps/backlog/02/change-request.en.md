A member asks what they have borrowed. Add `GET /api/members/{id}/loans` as this contract says.

- `GET /api/members/{id}/loans`: answers 200 with a list of the member's loans, open and returned, each as `GET /api/loans/{id}` gives it. Answers 404 if the member does not exist.
