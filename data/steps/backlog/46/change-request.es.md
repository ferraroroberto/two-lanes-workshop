Quien viene a por la tienda de campaña siempre se olvida del hornillo. Que el mostrador pueda agrupar herramientas en kits.

- `POST /api/kits` con `{name, tool_ids}`: responde 201 con `{id}`. Responde 422 si falta un campo, es de otro tipo o hay menos de dos herramientas, y 404 si alguna no existe.
- `GET /api/kits`: responde 200 con una lista de `{id, name, tool_ids, available}`; `available` es true cuando todas sus herramientas están `available`.
- `DELETE /api/kits/{id}`: responde 200 y el kit desaparece; sus herramientas se quedan. Responde 404 si no existe.
