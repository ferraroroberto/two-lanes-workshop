Los socios quieren pagar lo que deben en el mostrador. Añade `POST /api/members/{id}/payments` y muestra lo que aún se debe.

- `POST /api/members/{id}/payments` con `{amount_eur}`: responde 201. Responde 404 si el socio no existe, 422 si la cantidad no es un número entero mayor que 0, y 409 si es más de lo que el socio debe.
- `GET /api/members/{id}/fees` responde `{total_eur, paid_eur, owed_eur}`: lo que se le ha cobrado, lo que ha pagado y la diferencia.
