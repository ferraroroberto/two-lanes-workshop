# Tarjeta de respuestas, paso 2

- Una reserva que sale bien responde 201 y el socio va al final de la lista. Herramienta o socio que no existen: 404.
- Solo se reserva una herramienta `on_loan` o `reserved`. Una `available` da 409: que la tome prestada.
- Reservar una herramienta que ya tienes en préstamo: 409. Ponerse dos veces en la lista de la misma herramienta: 409, también si tu reserva es la que está lista.
- `GET /api/tools/{id}/waitlist` responde 200, con una lista vacía si nadie espera, y 404 si la herramienta no existe.
- La lista incluye la reserva lista, la primera, hasta que ese socio se lleva la herramienta.
- Al devolver una herramienta con lista, pasa a `reserved` para el primero: él puede llevársela (201), cualquier otro recibe 409, y al llevársela sale de la lista.
- Una reserva no se puede cancelar.
