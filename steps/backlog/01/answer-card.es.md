# Tarjeta de respuestas, petición 1

- `GET /api/loans/{id}` responde 200 con `{loan_id, tool_id, member_id, borrowed_on, due_on, returned_on}`; 404 si el préstamo no existe.
- `borrowed_on` y `returned_on` son la fecha de la aplicación (el reloj) el día del préstamo y el de la devolución.
- `due_on` es `borrowed_on` más 7 días, como ya lo cuentan las multas.
- Los préstamos devueltos se siguen encontrando, con su `returned_on`.
