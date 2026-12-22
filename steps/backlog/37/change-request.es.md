El voluntario del teléfono lleva los números apuntados en un papel. Que el mostrador pueda guardar el teléfono y el correo de cada socio.

- `PATCH /api/members/{id}` con cualquiera de `{name, phone, email}`: responde 200 con el socio tal como lo da `GET /api/members/{id}`. Responde 404 si el socio no existe, y 422 si un campo es de otro tipo.
- `GET /api/members/{id}` incluye `phone` y `email`, dos textos, o null hasta que se rellenan.
- La página del socio muestra los dos.
