# Tarjeta de respuestas, paso 1

- Un préstamo que sale bien responde 201 con `{loan_id}`. Una devolución que sale bien responde 200.
- Herramienta, socio o préstamo que no existen: 404.
- Prestar una herramienta que no está `available`, aunque la tenga ya ese mismo socio: 409. Devolver un préstamo ya devuelto: 409.
- Falta un campo o un tipo es incorrecto: 422. Si caben varios errores, primero el 422, luego el 404 y luego el 409.
- Una petición rechazada no cambia nada.
- Un socio puede tener tantas herramientas como quiera (de momento).
- Cualquiera puede devolver un préstamo: la petición no dice quién.
