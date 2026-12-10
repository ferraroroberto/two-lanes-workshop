# Tarjeta de respuestas, paso 4

- `/damage` pasa una herramienta `available` o `reserved` a `damaged`; `/repair-start`, de `damaged` a `under_repair`; `/repair-done`, de `under_repair` a `available`, o a `reserved` si hay lista. Responden 200.
- Los tres dan 404 si la herramienta no existe y 409 desde cualquier otro estado. Una herramienta `on_loan` no se daña con `/damage`: se marca al devolverla.
- Al devolver, `{"damaged": true}` la deja en `damaged`. El cuerpo no es obligatorio: sin cuerpo, `{}` o `damaged: false` es una devolución normal.
- Mientras está `damaged` o `under_repair`, un préstamo o una reserva nueva reciben 409.
- La lista de espera se conserva, en orden. Tras `repair-done`, el primero tiene la reserva lista.
- Las multas por retraso se aplican igual. No hay cargo por daños.
