El mostrador quiere ver qué está fuera y qué está roto. Que la lista de herramientas se pueda filtrar por estado.

- `GET /api/tools?status=<status>`: responde 200 solo con las herramientas en ese estado. Responde 422 con una palabra que no es un estado.
- `status` se puede usar junto con `q` y `category`.
