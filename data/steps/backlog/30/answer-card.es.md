# Tarjeta de respuestas, petición 30

- «Hoy o mañana» según el reloj de la aplicación. Si empatan, por `loan_id`.
- Los préstamos vencidos no están en esta lista: están en el informe de vencidos.
- La fecha de vencimiento es la que da `GET /api/loans/{id}`, con renovaciones y domingos incluidos.
