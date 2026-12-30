The library gets donated tools. Add `POST /api/tools` as this contract says.

- `POST /api/tools` with `{name, value_eur, category}`: answers 201 with `{id}`, and the new tool is `available`. Answers 422 if a field is missing or of the wrong type, if `value_eur` is negative, or if the category is not one of the four.
- The new tool shows in `GET /api/tools` and on the page like any other.
