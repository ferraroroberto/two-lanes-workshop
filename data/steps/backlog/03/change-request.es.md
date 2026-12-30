Los socios buscan por tipo de herramienta. Cada herramienta tiene una `category`, una de `garden`, `workshop`, `outdoors` y `home`, y la lista se puede filtrar por ella.

- Las herramientas de los datos iniciales: `workshop` para el taladro, la sierra circular, el cortador de azulejos y el detector de vigas; `garden` para la hidrolimpiadora, el cortasetos y la carretilla; `outdoors` para la tienda de campaña y el hornillo; `home` para la escalera, el proyector y la máquina de coser.
- `GET /api/tools` y `GET /api/tools/{id}` incluyen `category`.
- `GET /api/tools?category=<category>`: responde 200 solo con las herramientas de esa categoría. Responde 422 con cualquier otra palabra.
- La página muestra la categoría de cada herramienta en su fila.
