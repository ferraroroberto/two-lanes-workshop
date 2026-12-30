La gente deja dinero en el bote y nadie sabe cuánto entra. Que el mostrador apunte los donativos.

- `POST /api/donations` con `{amount_eur, donor}`: responde 201 con `{id}`. Responde 422 si la cantidad no es un número entero mayor que 0.
- `GET /api/donations`: responde 200 con `{total_eur, donations}`: la suma de todos y la lista, cada uno como `{id, amount_eur, donor, given_on}`, primero el más reciente.
