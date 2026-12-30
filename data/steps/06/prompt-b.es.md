Sigue prompts/grill.md: primero una ronda de preguntas, luego la spec en docs/specs/06-member-page-overdue.md, y solo después construye.

Es un fallo: antes de arreglarlo, escribe un test que lo reproduzca y enséñame que falla. Después arréglalo y enséñame que ese mismo test pasa.

Un aviso del mostrador: Noa tiene el hedge trimmer desde hace más de un mes. En la página principal sale como vencido, pero en su página de socia no: ahí parece que va bien.

- Sin endpoints nuevos: es un fallo.
- `GET /members/{id}`: cada préstamo vencido de la lista lleva la palabra `overdue`, igual que en la página principal.
