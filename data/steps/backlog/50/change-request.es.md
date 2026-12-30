Prestar el kit de acampada herramienta por herramienta es un lío. Que se pueda prestar entero de una vez.

- `POST /api/kits/{id}/loans` con `{member_id}`: responde 201 con `{loan_ids}`, un préstamo por herramienta del kit. Responde 404 si el kit o el socio no existen, y 409 si alguna de sus herramientas no se le puede prestar a ese socio.
- Si responde 409, no se presta ninguna.
