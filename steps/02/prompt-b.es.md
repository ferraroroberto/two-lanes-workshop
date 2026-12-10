Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/02-waitlist.md, y solo después construye.

Si una herramienta está prestada, un socio puede reservarla y entra en lista de espera. Al devolverla, pasa a reservada para el primero de la lista, y solo esa persona puede llevársela.

- `POST /api/reservations` con `{tool_id, member_id}`: responde 201 y el socio entra al final de la lista de espera de la herramienta. Responde 404 si la herramienta o el socio no existen, y 409 si las normas no lo permiten.
- `GET /api/tools/{id}/waitlist`: responde 200 con una lista de `{member_id}` en el orden de la cola, vacía si nadie espera. Responde 404 si la herramienta no existe.
- Al devolver una herramienta con lista de espera, pasa a `reserved` para el primero de la lista. Solo ese socio puede llevársela (201); cualquier otro recibe 409. Al llevársela, sale de la lista.
