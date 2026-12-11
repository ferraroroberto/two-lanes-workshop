Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/03-fees.md, y solo después construye.

Los préstamos vencen a los 7 días. Añade un reloj de pruebas (`PUT /api/clock`), marca los préstamos vencidos en la página y calcula multas de 1 € por día, máximo 20 € por préstamo.

- `PUT /api/clock` con `{today}` en formato `YYYY-MM-DD`: responde 200 y la fecha de la aplicación pasa a ser `today`. Responde 422 si no es una fecha ISO.
- `GET /api/members/{id}/fees`: responde 200 con `{total_eur}`. Responde 404 si el socio no existe.
- Un préstamo hecho el día D vence el día D+7 y está vencido desde el día D+8. Cuesta 1 € por cada día después del vencimiento, con un máximo de 20 € por préstamo.
- En la página, la fila de una herramienta con un préstamo vencido lleva la palabra `overdue`.

Has terminado cuando gate.bat está en verde: ejecútalo y pega su última línea.
