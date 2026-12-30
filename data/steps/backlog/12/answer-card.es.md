# Tarjeta de respuestas, petición 12

- `GET /api/tools?status=on_loan` responde 200 solo con las herramientas en ese estado, por orden de id; 422 con una palabra que no es un estado.
- Los estados son `available`, `on_loan`, `reserved`, `damaged` y `under_repair`.
- `overdue` no es un estado: 422.
- Un estado en el que no hay ninguna herramienta da 200 y una lista vacía.
