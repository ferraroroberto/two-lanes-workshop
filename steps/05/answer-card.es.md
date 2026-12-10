# Tarjeta de respuestas, paso 5

- `GET /api/members/{id}` responde 200, o 404 si el socio no existe. `active_loans` cuenta sus préstamos sin devolver.
- Un socio `basic` puede tener 1 préstamo activo y uno `plus`, 3. Un préstamo por encima del límite: 409.
- Las reservas no cuentan para el límite: un socio en el límite puede reservar. Pero si la herramienta reservada para él queda lista, prestársela da 409 y la reserva sigue.
- Una herramienta de más de 100 € retiene 20 € a un socio `basic`; una de 100 € justos, no. A un `plus`, nunca: su fianza es siempre 0.
- La fianza se libera al devolver, también si se devuelve dañada.
- La página lista también a cada socio con su nombre, su tipo y la fianza retenida.
