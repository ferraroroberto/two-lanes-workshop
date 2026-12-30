# Tarjeta de respuestas, petición 2

- `GET /api/members/{id}/loans` responde 200 con los préstamos del socio, abiertos y devueltos; 404 si el socio no existe.
- Orden: el préstamo más antiguo primero, por `loan_id`.
- Un socio sin préstamos recibe una lista vacía.
