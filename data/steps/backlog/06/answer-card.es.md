# Tarjeta de respuestas, petición 6

- `POST /api/loans/{id}/renew` responde 200 con el nuevo `{due_on}`: la fecha de vencimiento actual más 7 días. 404 si el préstamo no existe; 409 si ya se devolvió, ya se renovó o la herramienta tiene lista de espera.
- Un préstamo vencido no se puede renovar: 409.
- Se puede renovar el mismo día del vencimiento.
- Tras renovar, `GET /api/loans/{id}`, la página y las multas usan la fecha nueva.
