A member says they have lost the pressure washer. Let the desk mark a tool on loan as lost.

- `POST /api/tools/{id}/lost`: answers 200, and an `on_loan` tool becomes `lost`. It answers 404 if the tool does not exist, and 409 from any other status.
- The loan ends that day, and the member is charged the tool's value.
- `lost` is one more status: a lost tool can be neither borrowed nor reserved (409), and moves to no other status (409).
