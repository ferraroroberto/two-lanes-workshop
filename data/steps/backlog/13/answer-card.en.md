# Answer card, request 13

- `retire` takes `available` or `damaged` to `retired`; 404 for an unknown tool, 409 from any other status.
- Retiring a damaged tool that has a waitlist empties the waitlist.
- A retired tool never comes back: damage, repair and retire on it all get 409.
- `GET /api/tools?status=retired` lists the retired tools.
