Los voluntarios de reparación quieren saber quién tuvo una herramienta antes de que se rompiera. Añade `GET /api/tools/{id}/history` según este contrato.

- `GET /api/tools/{id}/history`: responde 200 con una lista de `{loan_id, member_id, borrowed_on, returned_on}`, una por préstamo de la herramienta, el más antiguo primero. Responde 404 si la herramienta no existe.
