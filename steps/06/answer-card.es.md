# Tarjeta de respuestas, paso 6

- Las 48 horas se miden con el reloj de la aplicación: si la herramienta queda libre el día D, ese socio puede llevársela el D o el D+1; desde el D+2 su reserva ha caducado.
- La reserva caducada sale de la lista y la siguiente pasa a estar lista. Si no queda nadie, la herramienta pasa a `available`.
- El plazo del siguiente empieza el día en que caducó la anterior, no el día en que alguien miró. Si el reloj salta del D al D+4: la primera caducó el D+2, la segunda el D+4, y la tercera está lista.
- Un `plus` nuevo no adelanta a una reserva lista: esa conserva el primer puesto hasta que se la llevan o caduca. El orden plus-antes-que-basic vale para los que aún esperan.
- Si se daña con una reserva lista, la reserva conserva el primer puesto, no corre el tiempo durante el daño y la reparación, y sus 48 horas empiezan de nuevo el día de `repair-done`.
- Quien perdió su reserva puede volver a reservar, al final de su tipo.
- La caducidad se ve en cada lectura y acción: la herramienta, la página, la lista y un préstamo.
