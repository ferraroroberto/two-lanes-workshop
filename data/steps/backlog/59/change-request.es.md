Iker necesita el proyector para la fiesta del barrio y quiere estar seguro de que ese día estará aquí. Que un socio pueda apartar una herramienta para una fecha.

- `POST /api/bookings` con `{tool_id, member_id, date}`: responde 201 con `{id}`. Responde 404 si la herramienta o el socio no existen, 422 si falta un campo o `date` no es una fecha, y 409 si la fecha no es posterior a hoy o hay otra fecha apartada de esa herramienta a 7 días o menos.
- `GET /api/tools/{id}/bookings`: responde 200 con una lista de `{id, member_id, date}`, primero la fecha más temprana. Responde 404 si la herramienta no existe.
- `POST /api/loans`: responde 409 si el préstamo a otro socio vencería en la fecha apartada o después.
