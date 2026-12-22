Los voluntarios de reparaciones prefieren mirar una herramienta antes de que se rompa. Cada 5 préstamos, a una herramienta le toca revisión.

- `GET /api/reports/checks`: responde 200 con una lista de `{tool_id, name, loans_since_check}`, una por herramienta con 5 préstamos o más desde su última revisión, primero la que más lleva.
- `POST /api/tools/{id}/checks`: responde 200, queda revisada y su cuenta empieza de cero. Responde 404 si la herramienta no existe, y 409 si está `on_loan` o `retired`.
