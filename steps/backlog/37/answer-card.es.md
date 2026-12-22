# Tarjeta de respuestas, petición 37

- Los campos que no van en el cuerpo no cambian. Un cuerpo vacío responde 200 y no cambia nada.
- `phone: null` o `email: null` borra el dato; `name: null` recibe 422.
- El nivel no se edita aquí: un cuerpo con `tier` recibe 422.
- No se comprueba que el teléfono o el correo tengan buena forma: es texto libre.
- Los datos de un socio que se ha ido también se pueden corregir.
