La junta quiere comprar un segundo ejemplar de lo que más sale. Añade `GET /api/reports/most-borrowed` según este contrato.

- `GET /api/reports/most-borrowed`: responde 200 con una lista de `{tool_id, name, loans}`, una por herramienta prestada alguna vez, primero la que más préstamos tiene.
