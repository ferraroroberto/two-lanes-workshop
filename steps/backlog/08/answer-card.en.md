# Answer card, request 8

- `damage` takes `available` or `reserved` to `damaged`; `repair-start` takes `damaged` to `under_repair`; `repair-done` takes `under_repair` to `available`, or `reserved` with a waitlist. 404 for an unknown tool, 409 from any other status.
- While a tool is `damaged` or `under_repair`, a loan or a new reservation gets 409.
- The return body is optional: no body, `{}` and `damaged: false` are a normal return.
- Damage on a tool that is `on_loan` gets 409: it is reported on return.
- The waitlist is kept, in order. After `repair-done` the first member holds the ready reservation.
- Late fees apply as usual on a damaged return. There is no damage charge.
