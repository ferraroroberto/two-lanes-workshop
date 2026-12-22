Cada mes la junta pide las mismas cuentas y alguien las hace a mano. Añade `GET /api/reports/month` según este contrato.

- `GET /api/reports/month?month=<YYYY-MM>`: responde 200 con `{loans, returns, new_members, donations_eur}`: los préstamos hechos ese mes, las devoluciones, las altas de socios y lo recibido en donativos. Responde 422 si `month` falta o no es un mes.
