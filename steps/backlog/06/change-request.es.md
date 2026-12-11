Los socios piden una semana más. Añade `POST /api/loans/{id}/renew` según este contrato.

- `POST /api/loans/{id}/renew`: responde 200 con `{due_on}`, la fecha de vencimiento del préstamo 7 días más tarde. Responde 404 si el préstamo no existe, y 409 si ya se devolvió, si ya se renovó una vez o si alguien espera la herramienta.
