En la puerta hay un papel para cada cosa: «hacen falta voluntarios el sábado», «ya tenemos brocas nuevas». Que esos avisos salgan en la página hasta el día en que dejan de valer.

- `POST /api/notices` con `{text, until}`: responde 201 con `{id}`. Responde 422 si falta un campo, el texto está vacío o `until` no es una fecha.
- `GET /api/notices`: responde 200 con los avisos que siguen valiendo, cada uno como `{id, text, until}`.
- `DELETE /api/notices/{id}`: responde 200 y el aviso desaparece. Responde 404 si no existe.
- La página muestra los avisos que siguen valiendo.
