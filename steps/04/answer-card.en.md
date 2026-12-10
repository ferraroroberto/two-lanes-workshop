# Answer card, step 4

- `/damage` turns an `available` or `reserved` tool `damaged`; `/repair-start`, `damaged` to `under_repair`; `/repair-done`, `under_repair` to `available`, or to `reserved` when there is a waitlist. They answer 200.
- All three answer 404 if the tool does not exist and 409 from any other status. An `on_loan` tool is not damaged through `/damage`: it is marked on return.
- On return, `{"damaged": true}` leaves it `damaged`. The body is optional: no body, `{}` or `damaged: false` is a normal return.
- While it is `damaged` or `under_repair`, a loan or a new reservation gets 409.
- The waitlist is kept, in order. After `repair-done`, the first member holds the ready reservation.
- Late fees apply as usual. There is no damage charge.
