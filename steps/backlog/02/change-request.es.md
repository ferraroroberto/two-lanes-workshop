Un socio pregunta qué tiene prestado. Añade `GET /api/members/{id}/loans` según este contrato.

- `GET /api/members/{id}/loans`: responde 200 con una lista de los préstamos del socio, abiertos y devueltos, cada uno como lo da `GET /api/loans/{id}`. Responde 404 si el socio no existe.
