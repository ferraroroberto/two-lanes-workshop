Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/04-repair.md, y solo después construye.

Antes de construir, refactoriza el código al modelo de estados de docs/state-machine.md, con las palabras de GLOSSARY.md, y deja gate.bat en verde. Luego añade esto:

Al devolver, se puede marcar una herramienta como dañada. Pasa a reparación y vuelve a estar disponible al terminar, o reservada si hay lista de espera. Mientras esté dañada o en reparación no se presta ni se reserva.

- `POST /api/tools/{id}/damage`: responde 200 y una herramienta `available` o `reserved` pasa a `damaged`.
- `POST /api/tools/{id}/repair-start`: responde 200 y una herramienta `damaged` pasa a `under_repair`.
- `POST /api/tools/{id}/repair-done`: responde 200 y una herramienta `under_repair` pasa a `available`, o a `reserved` si la lista de espera no está vacía.
- Estos tres responden 404 si la herramienta no existe, y 409 desde cualquier otro estado.
- `POST /api/loans/{id}/return` acepta `{damaged}`: con `damaged: true`, la herramienta devuelta pasa a `damaged`.
- Mientras una herramienta esté `damaged` o `under_repair`, un préstamo o una reserva nueva reciben 409.
