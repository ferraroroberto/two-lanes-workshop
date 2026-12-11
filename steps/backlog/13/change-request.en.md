Some tools are past saving. Add `POST /api/tools/{id}/retire`: a retired tool stays on the list with the status `retired`, and can be neither borrowed nor reserved.

- `POST /api/tools/{id}/retire`: answers 200, and an `available` or `damaged` tool becomes `retired`. Answers 404 if the tool does not exist, and 409 from any other status.
- A loan or a reservation for a `retired` tool gets 409.
- The page shows `retired` in the tool's row.
