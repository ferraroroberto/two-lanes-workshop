There are two member tiers: Basic (1 active loan) and Plus (3). Tools worth more than €100 need a €20 deposit from Basic members. Show each member's tier and the deposit held on the page.

- `GET /api/members/{id}`: answers 200 with `{tier, active_loans, deposit_held_eur}`. Answers 404 if the member does not exist.
- `tier` is `basic` or `plus`. `active_loans` is the number of the member's loans not yet returned.
- A `basic` member may hold 1 active loan, a `plus` member 3. A loan beyond the limit gets 409.
- A tool worth more than €100 holds a €20 deposit from a `basic` member, released when it is returned.
- The page also lists every member with their name, tier and deposit held.
