The board wants to buy a second one of whatever goes out the most. Add `GET /api/reports/most-borrowed` as this contract says.

- `GET /api/reports/most-borrowed`: answers 200 with a list of `{tool_id, name, loans}`, one per tool that was ever lent, the one with the most loans first.
