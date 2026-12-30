Retiramos la carretilla y un vecino la ha arreglado. Dijimos que una herramienta retirada no vuelve nunca; damos marcha atrás: ahora puede volver.

- `POST /api/tools/{id}/unretire`: responde 200 y una herramienta `retired` pasa a `available`. Responde 404 si la herramienta no existe, y 409 desde cualquier otro estado.
