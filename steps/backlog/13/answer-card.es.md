# Tarjeta de respuestas, petición 13

- `retire` lleva `available` o `damaged` a `retired`; 404 si la herramienta no existe, 409 desde cualquier otro estado.
- Retirar una herramienta dañada con lista de espera vacía la lista.
- Una herramienta retirada no vuelve: dañarla, repararla o retirarla de nuevo recibe 409.
- `GET /api/tools?status=retired` lista las herramientas retiradas.
