La fiesta del barrio se ha suspendido y nadie sabe cómo soltar el proyector. Que un socio pueda ver lo que tiene apartado y anularlo.

- `GET /api/members/{id}/bookings`: responde 200 con una lista de `{id, tool_id, date}`, primero la fecha más temprana. Responde 404 si el socio no existe.
- `DELETE /api/bookings/{id}`: responde 200 y la herramienta deja de estar apartada para esa fecha. Responde 404 si no existe.
