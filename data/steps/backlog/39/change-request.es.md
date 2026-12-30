La biblioteca cierra algunos festivos y los voluntarios no se acuerdan de cuáles. Que el mostrador lleve la lista de días cerrados.

- `GET /api/closed-days`: responde 200 con una lista de `{date, reason}`, primero la fecha más temprana.
- `POST /api/closed-days` con `{date, reason}`: responde 201. Responde 422 si `date` no es una fecha `YYYY-MM-DD` o falta un campo, y 409 si ese día ya está en la lista.
- `DELETE /api/closed-days/{date}`: responde 200 y el día sale de la lista. Responde 404 si no estaba.
- La página muestra los días cerrados que quedan por venir, con su motivo.
