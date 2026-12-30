# Tarjeta de respuestas, petición 3

- Las cuatro categorías son `garden`, `workshop`, `outdoors` y `home`; la petición da la de cada herramienta inicial.
- `GET /api/tools?category=garden` responde 200 solo con las herramientas de esa categoría, por orden de id; 422 con cualquier otra palabra.
- Sin `category`, la lista son todas las herramientas, como antes.
- La categoría se escribe en minúsculas, en la API y en la página.
