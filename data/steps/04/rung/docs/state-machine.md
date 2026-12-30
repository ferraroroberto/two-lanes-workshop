# Tool state machine

One type, one function, and one place that knows the rules.

## The type

`ToolStatus` is a `StrEnum` with `available`, `on_loan`, `reserved`, `damaged`,
`under_repair` and `unknown`. No status string is written anywhere else.

`unknown` is a state of its own: the facts do not add up, such as an open loan on
a damaged tool. The code never guesses; it reports `unknown` and a test pins the case.

## The function

`derive_status(tool, loans, waitlist, today) -> ToolStatus` is pure: no I/O, no
global state, no stored status field to keep in step. Every endpoint and the page
call it; nothing else decides a status.

## Transitions

| From | Event | To |
|---|---|---|
| available | loan | on_loan |
| on_loan | return | available, or reserved when the waitlist is not empty |
| on_loan | return marked damaged | damaged |
| reserved | loan by the first member in the waitlist | on_loan |
| available, reserved | damage | damaged |
| damaged | repair-start | under_repair |
| under_repair | repair-done | available, or reserved when the waitlist is not empty |

Any other event is refused with 409 and changes nothing. A new transition goes in
this table first, then in the code, with a test.
