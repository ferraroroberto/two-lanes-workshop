Los socios preguntan de qué son los 17 € y en el mostrador no sabemos qué decir. Añade `GET /api/members/{id}/charges` según este contrato.

- `GET /api/members/{id}/charges`: responde 200 con una lista de `{kind, name, amount_eur}`: una línea `late_fee` por préstamo con multa, con el nombre de la herramienta, y una línea `purchase` por compra de material, con el nombre del material. Responde 404 si el socio no existe.
