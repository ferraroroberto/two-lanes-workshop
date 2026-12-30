Las herramientas viven ahora en estantes numerados, y algunos nombres y valores se escribieron mal. Cada herramienta tiene un `shelf`, y una herramienta se puede editar.

- `GET /api/tools` y `GET /api/tools/{id}` incluyen `shelf`, un texto como `B3`, o null hasta que se le asigne uno.
- `PATCH /api/tools/{id}` con cualquiera de `{name, value_eur, category, shelf}`: responde 200 con la herramienta tal como la da `GET /api/tools/{id}`. Responde 404 si la herramienta no existe, 422 con un tipo incorrecto, un valor negativo o una categoría desconocida, y 409 con una herramienta `retired`.
- La página muestra el estante de cada herramienta en su fila.
