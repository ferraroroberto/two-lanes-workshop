Vecinos nuevos quieren hacerse socios. Añade `POST /api/members` según este contrato.

- `POST /api/members` con `{name, tier}`: responde 201 con `{id}`. Responde 422 si falta un campo o tiene un tipo incorrecto, o si el nivel no es `basic` ni `supporter`.
- El socio nuevo aparece en `GET /api/members` y en la página.
