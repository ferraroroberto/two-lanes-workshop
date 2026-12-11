El mostrador necesita tener a mano a los socios. Añade `GET /api/members` y `GET /api/members/{id}` según este contrato, y lista los socios en la página.

- `GET /api/members`: responde 200 con una lista de `{id, name, tier}`.
- `GET /api/members/{id}`: responde 200 con `{id, name, tier, active_loans}`. Responde 404 si el socio no existe.
- La página lista todos los socios con su nombre y su nivel.
