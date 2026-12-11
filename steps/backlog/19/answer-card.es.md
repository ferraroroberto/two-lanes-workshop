# Tarjeta de respuestas, petición 19

- Un préstamo renovado solo está vencido después de su nueva fecha: el informe, las multas y la página coinciden con `GET /api/loans/{id}`.
- Antes de la nueva fecha, el préstamo no está en `GET /api/reports/overdue`, su multa es 0 y su fila no dice `overdue`.
