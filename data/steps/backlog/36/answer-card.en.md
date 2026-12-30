# Answer card, request 36

- `ready` is true only for the first entry, and only while the tool is `reserved` for that member.
- While the tool is `on_loan`, `damaged` or `under_repair`, every entry has `ready` false.
- The order is the one the waitlist already keeps: the ready one first, then supporters, then basic members.
