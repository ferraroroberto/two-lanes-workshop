# Tarjeta de respuestas, petición 8

- `damage` lleva `available` o `reserved` a `damaged`; `repair-start` lleva `damaged` a `under_repair`; `repair-done` lleva `under_repair` a `available`, o a `reserved` con lista de espera. 404 si la herramienta no existe, 409 desde cualquier otro estado.
- Mientras una herramienta esté `damaged` o `under_repair`, un préstamo o una reserva nueva reciben 409.
- El cuerpo de la devolución es opcional: sin cuerpo, `{}` y `damaged: false` son una devolución normal.
- Marcar dañada una herramienta `on_loan` recibe 409: se avisa al devolverla.
- La lista de espera se conserva, en orden. Tras `repair-done`, el primero tiene la reserva lista.
- Las multas por retraso se aplican igual en una devolución dañada. No hay cargo por daños.
