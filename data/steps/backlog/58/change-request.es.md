Los socios nos piden herramientas que no tenemos y se nos olvida. Que puedan proponerlas y apoyar las propuestas de otros.

- `POST /api/suggestions` con `{member_id, name}`: responde 201 con `{id}`. Responde 404 si el socio no existe, y 422 si falta un campo, el nombre está vacío o es de otro tipo.
- `POST /api/suggestions/{id}/votes` con `{member_id}`: responde 201 y la propuesta gana un voto. Responde 404 si la propuesta o el socio no existen, y 409 si ese socio ya la había votado.
- `GET /api/suggestions`: responde 200 con una lista de `{id, name, votes}`, primero la más votada.
