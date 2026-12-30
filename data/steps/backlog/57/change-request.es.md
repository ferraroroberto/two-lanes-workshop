La sierra circular volvió sin la protección: quien se la llevó no había usado nunca una. Una herramienta `expert` solo se presta a quien ha recibido la charla de seguridad.

- `POST /api/members/{id}/briefing`: responde 200 y queda apuntado que el socio ha recibido la charla hoy. Responde 404 si el socio no existe.
- `GET /api/members/{id}` añade `briefed_on`, la fecha de la charla, o null si no la ha recibido.
- `POST /api/loans`: responde 409 si la herramienta es `expert` y el socio no ha recibido la charla.
