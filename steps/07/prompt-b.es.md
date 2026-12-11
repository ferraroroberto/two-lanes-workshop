Sigue prompts/grill.md para la ronda de preguntas: primero una ronda, y espera mis respuestas antes de tocar el código.

Luego reproduce el fallo con un test que falle, ejecútalo y enséñame que falla. Después arréglalo, deja gate.bat en verde y añade una línea a ## Lessons en .github/copilot-instructions.md.

Noa dice: «la tienda de campaña aparece como disponible pero no me deja llevármela». Arréglalo.

- No hay endpoints nuevos.
- En todo momento, la página, `GET /api/tools/{id}` y una petición a `POST /api/loans` deben estar de acuerdo. Con `available`, el préstamo da 201 a cualquier socio dentro de su límite; con `reserved`, 201 solo al primero de la lista de espera y 409 a los demás; con `on_loan`, `damaged` o `under_repair`, 409.
