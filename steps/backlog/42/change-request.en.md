People leave money in the jar, and nobody knows how much comes in. Let the desk write down the donations.

- `POST /api/donations` with `{amount_eur, donor}`: answers 201 with `{id}`. Answers 422 if the amount is not a whole number above 0.
- `GET /api/donations`: answers 200 with `{total_eur, donations}`: the sum of them all and the list, each as `{id, amount_eur, donor, given_on}`, the newest first.
