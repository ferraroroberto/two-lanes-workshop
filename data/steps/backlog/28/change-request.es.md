Hay socios que se mudan. Añade `POST /api/members/{id}/leave`: un socio que se ha ido sigue registrado, pero no puede llevarse ni reservar nada.

- `POST /api/members/{id}/leave`: responde 200. Responde 404 si el socio no existe, y 409 si tiene un préstamo activo o debe multas.
- `GET /api/members` y `GET /api/members/{id}` añaden `active`: false para un socio que se ha ido, true para el resto.
- Un préstamo o una reserva para un socio que se ha ido recibe 409.
