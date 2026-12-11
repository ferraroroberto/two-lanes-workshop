El voluntario del teléfono quiere además avisar antes del retraso. Añade `GET /api/reports/due-soon` según este contrato.

- `GET /api/reports/due-soon`: responde 200 con una lista de `{loan_id, tool_id, member_id, due_on}`, una por préstamo abierto que vence hoy o mañana, primero la fecha de vencimiento más temprana.
