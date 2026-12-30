La aseguradora nos pide el inventario cada año. Añade una exportación en CSV.

- `GET /api/reports/inventory`: responde 200 con un archivo CSV (`text/csv`): una cabecera `id,name,category,shelf,value_eur,status` y una línea por herramienta.
