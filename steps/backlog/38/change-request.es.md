Los voluntarios de reparaciones dejan papelitos pegados en las herramientas: «la hoja se atasca», «cárgalo la noche antes». Que puedan escribir esas notas en la aplicación.

- `POST /api/tools/{id}/notes` con `{text}`: responde 201 con `{id}`. Responde 404 si la herramienta no existe, y 422 si el texto falta, está vacío o es de otro tipo.
- `GET /api/tools/{id}/notes`: responde 200 con una lista de `{id, text, written_on}`, primero la más reciente. Responde 404 si la herramienta no existe.
- `DELETE /api/tools/{id}/notes/{note_id}`: responde 200 y la nota desaparece. Responde 404 si la herramienta no existe o no tiene esa nota.
