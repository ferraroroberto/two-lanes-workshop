La mitad de las llamadas son para preguntar a qué hora abrimos. Que el horario esté en la página y el mostrador pueda cambiarlo.

- `GET /api/hours`: responde 200 con una lista de siete `{day, opens, closes}`, de `monday` a `sunday`, con las horas como `HH:MM`, o null el día que no hay horario.
- `PUT /api/hours/{day}` con `{opens, closes}`: responde 200. Responde 404 si `day` no es un día de la semana, y 422 si falta un campo, una hora no es `HH:MM` o se cierra antes de abrir.
- La página muestra el horario.
