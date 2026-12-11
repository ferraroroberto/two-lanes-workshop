# Tarjeta de respuestas, petición 36

- `ready` es true solo para la primera entrada, y solo mientras la herramienta esté `reserved` para ese socio.
- Mientras la herramienta esté `on_loan`, `damaged` o `under_repair`, todas las entradas tienen `ready` a false.
- El orden es el que ya tiene la lista: primero la reserva lista, luego los supporters, luego los basic.
