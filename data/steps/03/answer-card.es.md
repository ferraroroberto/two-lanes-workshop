# Tarjeta de respuestas, paso 3

- `PUT /api/clock` responde 200 y la fecha de la aplicación pasa a ser `today`; 422 si no es una fecha ISO. Antes del primer `PUT`, la fecha es la del ordenador.
- El reloj puede ir hacia atrás, pero eso no se prueba.
- Un préstamo del día D vence el D+7 y está vencido desde el D+8: 1 € por cada día después del vencimiento, máximo 20 € por préstamo.
- `overdue` no es un estado: la herramienta sigue `on_loan`.
- `GET /api/members/{id}/fees` responde 200 con `{total_eur}`, la suma de todos sus préstamos, abiertos y devueltos; puede pasar de 20 €. 404 si el socio no existe.
- Al devolver, la multa se queda como estaba ese día. Nadie la paga.
- Las multas no impiden tomar prestado ni reservar.
