El tesorero pregunta cuánto cuesta cada reparación y nadie lo sabe. Que quede apuntado.

- `POST /api/tools/{id}/repair-done` acepta `{cost_eur}`, un número entero de 0 en adelante. Responde 422 con otra cosa.
- `GET /api/tools/{id}/repairs`: responde 200 con una lista de `{started_on, done_on, cost_eur}`, una por reparación de la herramienta, primero la más antigua. Responde 404 si la herramienta no existe.
