# Answer card, request 19

- A renewed loan is overdue only after its new due date: the report, the fees and the page agree with `GET /api/loans/{id}`.
- Before the new due date, the loan is not in `GET /api/reports/overdue`, its fee is 0 and its row does not say `overdue`.
