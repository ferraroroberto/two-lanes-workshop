Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/06-expiry.md, y solo después construye.

Lee docs/adr/. Antes de construir, escribe docs/adr/001-reservation-expiry.md a partir de docs/adr/0000-template.md: por qué la caducidad se calcula a partir del reloj en vez de guardarse con un temporizador. Luego implementa.

Cambio de normas: una reserva lista caduca a las 48 h y pasa al siguiente. La lista de espera ordena primero a los Plus y luego por orden de llegada.

- No hay endpoints nuevos; cambian las normas.
- Una reserva lista caduca 48 horas después de que la herramienta quede libre, medidas con el reloj de la aplicación. Si queda libre el día D, ese socio puede llevársela el día D o el D+1; desde el D+2 su reserva ha caducado.
- La reserva caducada sale de la lista de espera y la siguiente pasa a estar lista. Si no queda nadie, la herramienta pasa a `available`.
- La lista de espera pone a los socios `plus` antes que a los `basic`, y dentro de cada tipo, por orden de llegada.
