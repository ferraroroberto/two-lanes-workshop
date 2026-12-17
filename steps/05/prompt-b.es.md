Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/05-lost.md, y solo después construye.

Un socio dice que ha perdido la pressure washer. Deja que el mostrador marque como perdida una herramienta prestada.

- `POST /api/tools/{id}/lost`: responde 200, y una herramienta `on_loan` pasa a `lost`. Responde 404 si la herramienta no existe, y 409 desde cualquier otro estado.
- El préstamo termina ese día, y al socio se le cobra el valor de la herramienta.
- `lost` es un estado más: una herramienta perdida no se presta ni se reserva (409), y no pasa a ningún otro estado (409).
