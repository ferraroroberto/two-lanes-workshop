# Tarjeta de respuestas, petición 11

- `GET /api/tools?q=saw` responde 200 con las herramientas cuyo nombre contiene `saw`, sin distinguir mayúsculas, por orden de id.
- Sin coincidencias, 200 y una lista vacía.
- Un `q` vacío lista todas las herramientas.
- Con `q` y `category`, una herramienta tiene que cumplir los dos.
