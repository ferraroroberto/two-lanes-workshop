Members ask what the €17 is for, and at the desk we do not know what to say. Add `GET /api/members/{id}/charges` as this contract says.

- `GET /api/members/{id}/charges`: answers 200 with a list of `{kind, name, amount_eur}`: a `late_fee` line per loan with a late fee, with the tool's name, and a `purchase` line per purchase of supplies, with the supply's name. Answers 404 if the member does not exist.
