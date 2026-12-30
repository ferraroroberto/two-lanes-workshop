# Answer card, request 37

- Fields left out of the body do not change. An empty body answers 200 and changes nothing.
- `phone: null` or `email: null` clears it; `name: null` gets 422.
- The tier is not edited here: a body with `tier` gets 422.
- Nobody checks that the phone or the email looks right: it is free text.
- The details of a member who left can be corrected too.
