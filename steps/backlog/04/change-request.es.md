La biblioteca recibe herramientas donadas. Añade `POST /api/tools` según este contrato.

- `POST /api/tools` con `{name, value_eur, category}`: responde 201 con `{id}`, y la herramienta nueva está `available`. Responde 422 si falta un campo o tiene un tipo incorrecto, si `value_eur` es negativo o si la categoría no es una de las cuatro.
- La herramienta nueva aparece en `GET /api/tools` y en la página como cualquier otra.
