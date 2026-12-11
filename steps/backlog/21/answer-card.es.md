# Tarjeta de respuestas, petición 21

- Todas las herramientas empiezan con `shelf` a null; `PATCH` lo asigna. Los campos que no van en el cuerpo no cambian.
- `status` no se puede editar: un cuerpo con `status` recibe 422.
- Un cuerpo vacío responde 200 y no cambia nada.
- Un valor nuevo no cambia una fianza ya retenida; se usa en el siguiente préstamo.
- `shelf: null` borra el estante.
