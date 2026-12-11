Algunos socios se llevan demasiadas herramientas a la vez. Un socio `basic` puede tener 2 préstamos activos y uno `plus` 4. Un préstamo por encima del límite recibe 409.

- No hay endpoints nuevos.
- `POST /api/loans`: responde 409 cuando el socio ya tiene tantos préstamos activos como permite su nivel.
