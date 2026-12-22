We retired the wheelbarrow, and a neighbour has mended it. We said a retired tool never comes back; we take that back: now it can.

- `POST /api/tools/{id}/unretire`: answers 200, and a `retired` tool becomes `available`. Answers 404 if the tool does not exist, and 409 from any other status.
