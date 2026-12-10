# Tarjeta de respuestas, paso 7

- El caso de Noa: reservar, dejar que caduque la reserva, dañar y reparar. Después, y en cualquier otro momento, la página, `GET /api/tools/{id}` y un préstamo coinciden.
- Con `available`, un préstamo da 201 a cualquier socio dentro de su límite.
- Con `reserved`, 201 solo al primero de la lista (dentro de su límite) y 409 a los demás.
- Con `on_loan`, `damaged` o `under_repair`, 409.
