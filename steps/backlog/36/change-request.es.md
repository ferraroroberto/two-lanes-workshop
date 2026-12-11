El mostrador lee la lista de espera en voz alta y quiere nombres, no números. Cada entrada de la lista da también el nombre del socio y si su reserva es la que está lista.

- `GET /api/tools/{id}/waitlist`: responde 200 con una lista de `{member_id, name, ready}`, en el orden de la cola. Responde 404 si la herramienta no existe.
