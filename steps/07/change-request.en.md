The insurer asks for the inventory every year. Add a CSV export.

- `GET /api/reports/inventory`: answers 200 with a CSV file (`text/csv`): a header `id,name,category,shelf,value_eur,status` and one line per tool.
