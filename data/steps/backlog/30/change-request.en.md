The phone volunteer also wants to remind people before they are late. Add `GET /api/reports/due-soon` as this contract says.

- `GET /api/reports/due-soon`: answers 200 with a list of `{loan_id, tool_id, member_id, due_on}`, one per open loan due today or tomorrow, the earliest due date first.
