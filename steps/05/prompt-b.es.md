Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/05-tiers.md, y solo después construye.

Antes de construir, ejecuta `python ratchet.py --init` una sola vez y comprueba que gate.bat está en verde. Si un archivo o una función pasa del límite, divídelo; nunca subas el límite.

Hay dos tipos de socio: Básico (1 préstamo activo) y Plus (3). Las herramientas de más de 100 € exigen una fianza de 20 € a los socios Básicos. Muestra en la página el tipo de socio y la fianza retenida.

- `GET /api/members/{id}`: responde 200 con `{tier, active_loans, deposit_held_eur}`. Responde 404 si el socio no existe.
- `tier` es `basic` o `plus`. `active_loans` es el número de préstamos del socio aún sin devolver.
- Un socio `basic` puede tener 1 préstamo activo, y uno `plus`, 3. Un préstamo por encima del límite recibe 409.
- Una herramienta que vale más de 100 € retiene una fianza de 20 € a un socio `basic`, que se libera al devolverla.
- La página lista también a cada socio con su nombre, su tipo y la fianza retenida.
