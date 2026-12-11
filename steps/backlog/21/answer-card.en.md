# Answer card, request 21

- Every tool starts with `shelf` null; `PATCH` sets it. Fields left out of the body do not change.
- `status` cannot be edited: a body with `status` gets 422.
- An empty body answers 200 and changes nothing.
- A new value does not change a deposit already held; the next loan uses it.
- `shelf: null` clears the shelf.
