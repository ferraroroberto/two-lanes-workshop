En el mostrador, los voluntarios quieren todo lo de un socio en una sola pantalla. Añade una página en `GET /members/{id}`.

- `GET /members/{id}`: responde 200 con una página HTML que muestra el nombre y el nivel del socio, una fila por préstamo abierto con el nombre de la herramienta y su fecha de vencimiento, y lo que el socio debe. Responde 404 si el socio no existe.
- La página principal enlaza cada socio con su página.
