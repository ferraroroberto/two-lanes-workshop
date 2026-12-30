# Tarjeta de respuestas, petición 4

- `POST /api/tools` responde 201 con `{id}`; la herramienta está `available`. 422 si falta un campo, un tipo es incorrecto, `value_eur` es negativo o la categoría no existe.
- El id nuevo es uno más que el id más alto hasta ahora.
- Dos herramientas pueden llamarse igual.
- Se admite un valor de 0.
- Como todo lo demás, una herramienta nueva dura hasta que la aplicación se reinicia.
