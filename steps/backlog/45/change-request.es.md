Noa quiere empezar a apoyar a la biblioteca, y hoy la única manera es darse de alta otra vez. Que un socio pueda cambiar de nivel.

- `PUT /api/members/{id}/tier` con `{tier}`: responde 200 y el socio pasa a ese nivel. Responde 404 si el socio no existe, 422 si el nivel no es `basic` ni `supporter`, y 409 si el socio se ha ido.
