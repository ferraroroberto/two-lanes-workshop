Every Monday a volunteer phones the members who are late. Add `GET /api/reports/overdue` as this contract says.

- `GET /api/reports/overdue`: answers 200 with a list of `{loan_id, tool_id, member_id, due_on, days_overdue}`, one per open loan that is overdue, the most days overdue first.
