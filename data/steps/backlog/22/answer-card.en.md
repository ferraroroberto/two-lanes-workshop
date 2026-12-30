# Answer card, request 22

- A payment of any whole amount up to what is owed is accepted: paying in parts is fine.
- `paid_eur` is the sum of the member's payments; `owed_eur` is `total_eur` minus `paid_eur`.
- Paying more than is owed gets 409 and changes nothing.
- A payment pays the member's fees as a whole, not one loan's.
