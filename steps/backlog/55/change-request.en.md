People borrow the sander and ask us for sandpaper. Let the desk sell supplies and put them on the member's account.

- `POST /api/supplies` with `{name, price_eur, stock}`: answers 201 with `{id}`. Answers 422 if a field is missing, of the wrong type, or if the price or the stock is negative.
- `GET /api/supplies`: answers 200 with a list of `{id, name, price_eur, stock}`.
- `POST /api/supplies/{id}/sales` with `{member_id, quantity}`: answers 201 with `{total_eur}`, the price times the quantity. The stock goes down, and the member is charged that total. Answers 404 if the supply or the member does not exist, 422 if the quantity is not a whole number above 0, and 409 if there are not enough left.
