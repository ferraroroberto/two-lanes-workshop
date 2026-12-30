La gente se lleva la lijadora y nos pide lija. Que el mostrador venda material y lo apunte en la cuenta del socio.

- `POST /api/supplies` con `{name, price_eur, stock}`: responde 201 con `{id}`. Responde 422 si falta un campo, es de otro tipo, o el precio o las existencias son negativos.
- `GET /api/supplies`: responde 200 con una lista de `{id, name, price_eur, stock}`.
- `POST /api/supplies/{id}/sales` con `{member_id, quantity}`: responde 201 con `{total_eur}`, el precio por la cantidad. Bajan las existencias y al socio se le cobra ese total. Responde 404 si el material o el socio no existen, 422 si la cantidad no es un número entero mayor que 0, y 409 si no quedan bastantes.
