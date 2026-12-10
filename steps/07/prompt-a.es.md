Noa dice: «la tienda de campaña aparece como disponible pero no me deja llevármela». Arréglalo.

- No hay endpoints nuevos.
- En todo momento, la página, `GET /api/tools/{id}` y una petición a `POST /api/loans` deben estar de acuerdo. Con `available`, el préstamo da 201 a cualquier socio dentro de su límite; con `reserved`, 201 solo al primero de la lista de espera y 409 a los demás; con `on_loan`, `damaged` o `under_repair`, 409.
