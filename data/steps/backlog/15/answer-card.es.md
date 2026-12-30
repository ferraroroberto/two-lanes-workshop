# Tarjeta de respuestas, petición 15

- `GET /api/reports/overdue` lista los préstamos abiertos vencidos, primero los de más días de retraso; si empatan, por `loan_id`.
- `days_overdue` son los días desde el vencimiento: 1 el día siguiente.
- Un préstamo que vence hoy aún no está vencido.
- Los préstamos devueltos nunca aparecen.
- Un informe vacío es 200 y una lista vacía.
