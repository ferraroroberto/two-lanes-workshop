# Answer card, request 4

- `POST /api/tools` answers 201 with `{id}`; the tool is `available`. 422 for a missing field, a wrong type, a negative `value_eur` or an unknown category.
- The new id is one more than the highest id so far.
- Two tools may share a name.
- A value of 0 is allowed.
- Like everything else, a new tool lasts until the app restarts.
