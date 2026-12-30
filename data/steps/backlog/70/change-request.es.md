Llamamos a gente que nunca coge el teléfono. Que el mostrador pueda dejarle un mensaje a un socio.

- `POST /api/members/{id}/messages` con `{text}`: responde 201 con `{id}`. Responde 404 si el socio no existe, y 422 si el texto falta, está vacío o es de otro tipo.
- `GET /api/members/{id}/messages`: responde 200 con una lista de `{id, text, sent_on, read}`, primero el más reciente. Responde 404 si el socio no existe.
- `POST /api/members/{id}/messages/{message_id}/read`: responde 200 y el mensaje queda leído. Responde 404 si el socio no existe o no tiene ese mensaje.
- La página del socio muestra los mensajes sin leer.
