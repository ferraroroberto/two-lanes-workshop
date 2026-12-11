Algunas herramientas ya no tienen arreglo. Añade `POST /api/tools/{id}/retire`: una herramienta retirada sigue en la lista con el estado `retired`, y no se presta ni se reserva.

- `POST /api/tools/{id}/retire`: responde 200 y una herramienta `available` o `damaged` pasa a `retired`. Responde 404 si la herramienta no existe, y 409 desde cualquier otro estado.
- Un préstamo o una reserva de una herramienta `retired` recibe 409.
- La página muestra `retired` en la fila de la herramienta.
