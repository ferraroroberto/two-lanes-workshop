Los socios que nos apoyan dicen que con una sola renovación no les da tiempo a acabar las obras largas. Desde hoy, un socio `supporter` puede renovar un préstamo dos veces.

- No hay endpoints nuevos.
- `POST /api/loans/{id}/renew`: responde 409 en la tercera renovación de un `supporter`. Un socio `basic` sigue con una.
