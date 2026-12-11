Los planes cambian y los socios piden salir de una lista de espera. Añade `DELETE /api/tools/{id}/waitlist/{member_id}` según este contrato.

- `DELETE /api/tools/{id}/waitlist/{member_id}`: responde 200 y el socio sale de la lista de espera de la herramienta. Responde 404 si la herramienta no existe o el socio no está en su lista.
- Si era la reserva lista, la del siguiente pasa a estar lista, o la herramienta queda `available` si no queda nadie.
