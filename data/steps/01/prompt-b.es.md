Primero lee el repo y escribe docs/layout.md: qué hay y dónde va cada cosa. Luego implementa.

Los socios deben poder tomar prestada una herramienta y devolverla. Añade `POST /api/loans` y `POST /api/loans/{id}/return` según este contrato. La página debe mostrar el estado de cada herramienta y un botón para prestar y devolver.

- `POST /api/loans` con `{tool_id, member_id}`: responde 201 con `{loan_id}` y la herramienta pasa a `on_loan`. Responde 404 si la herramienta o el socio no existen, y 409 si la herramienta no está disponible.
- `POST /api/loans/{id}/return`: responde 200 y la herramienta vuelve a `available`. Responde 404 si el préstamo no existe, y 409 si ya se devolvió.
- Una petición mal formada (falta un campo o un tipo es incorrecto) recibe 422. Si caben varios errores, va primero el 422, luego el 404 y luego el 409. Una petición rechazada no cambia nada.
