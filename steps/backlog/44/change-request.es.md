Hay quien se lleva una herramienta y luego no se atreve a encenderla. Cada herramienta tiene un `level`, que es `easy`, `medium` o `expert`, para que la gente sepa qué se lleva.

- `GET /api/tools` y `GET /api/tools/{id}` incluyen `level`. Todas las herramientas empiezan en `easy`.
- `PATCH /api/tools/{id}` acepta también `level`: responde 422 con cualquier otra palabra.
- `GET /api/tools?level=<level>`: responde 200 solo con las herramientas de esa dificultad. Responde 422 con cualquier otra palabra.
- La página muestra la dificultad de cada herramienta en su fila.
