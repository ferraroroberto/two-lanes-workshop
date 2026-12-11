# Tarjeta de respuestas, petición 7

- `GET /api/members` responde 200 con todos los socios como `{id, name, tier}`, por orden de id.
- `GET /api/members/{id}` responde 200 con `{id, name, tier, active_loans}`; 404 si el socio no existe.
- `active_loans` es el número de préstamos del socio aún sin devolver.
- `tier` es `basic` o `plus`, como en los datos iniciales.
