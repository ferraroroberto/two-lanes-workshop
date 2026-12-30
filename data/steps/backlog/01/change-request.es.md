Los voluntarios del mostrador necesitan ver cuándo vence un préstamo. Añade `GET /api/loans/{id}` según este contrato.

- `GET /api/loans/{id}`: responde 200 con `{loan_id, tool_id, member_id, borrowed_on, due_on, returned_on}`, las fechas en `YYYY-MM-DD` y `returned_on` a null mientras el préstamo esté abierto. Responde 404 si el préstamo no existe.
