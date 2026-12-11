Cada lunes un voluntario llama a los socios que van con retraso. Añade `GET /api/reports/overdue` según este contrato.

- `GET /api/reports/overdue`: responde 200 con una lista de `{loan_id, tool_id, member_id, due_on, days_overdue}`, una por préstamo abierto vencido, primero los que llevan más días de retraso.
