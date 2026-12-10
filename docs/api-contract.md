# API contract

What the tool library app must do at the end of each step. The judge tests this document and nothing else, and each change request states its own step's part of it, without the "Settled" answers. The step's answer card (`steps/NN/answer-card.{es,en}.md`) carries those too, as the person in the room gives them. Step 0 is the untouched starter in `starter/`.

A rule added at one step holds in every later step, unless a later step changes it.

## All steps

- **Running.** The app object is `app.main:app`, importable from the app's root folder, so it starts with `python -m uvicorn app.main:app --port <port>`. State lives in memory and resets from `app/seed.json` on every start.
- **Data.** The tools and members are those in `starter/app/seed.json`. Every id (tool, member, loan, reservation) is an integer. Money is whole euros.
- **Statuses.** A tool has exactly one of `available`, `on_loan`, `reserved`, `damaged` or `under_repair`, spelled like that in the API and on the page.
- **Responses.** JSON bodies. A response may carry extra fields. Where no body is listed, the body is free and not tested.
- **Errors.** `422` for a malformed request (a missing field or a wrong type), `404` for an unknown id, `409` when a rule forbids the action in the current state. When more than one applies, they are checked in that order. The error text is free.
- **A refused request changes nothing.**
- **The page.** `GET /` returns HTML with one table row per tool, holding the tool's name and its current status word. How buttons and forms are built is free and not tested.

## Step 0: the starter

| Request | Success | Errors |
|---|---|---|
| `GET /api/tools` | `200`, a list of `{id, name, value_eur, status}`, in id order | |
| `GET /api/tools/{id}` | `200`, one `{id, name, value_eur, status}` | `404` unknown tool |
| `GET /` | `200`, the page | |

## Step 1: borrow and return

| Request | Success | Errors |
|---|---|---|
| `POST /api/loans` `{tool_id, member_id}` | `201 {loan_id}`; the tool becomes `on_loan` | `404` unknown tool or member; `409` the tool is not available to this member |
| `POST /api/loans/{id}/return` | `200`; the tool becomes `available` | `404` unknown loan; `409` already returned |

The page also offers a way to borrow and to return.

Settled:

- **How many tools may a member hold?** Any number (step 5 sets a limit).
- **A member borrows a tool they already hold?** `409`: it is not available.
- **Who may return a loan?** Anyone; the request names no member.

## Step 2: reservations and waitlist

| Request | Success | Errors |
|---|---|---|
| `POST /api/reservations` `{tool_id, member_id}` | `201`; the member joins the end of the tool's waitlist | `404` unknown tool or member; `409` see below |
| `GET /api/tools/{id}/waitlist` | `200`, a list of `{member_id}` in queue order, empty when nobody waits | `404` unknown tool |

On return, a tool with a waitlist becomes `reserved` for the first member in it. That is the **ready reservation**. Only that member can borrow the tool (`201`); anyone else gets `409`. Borrowing it removes them from the waitlist.

Settled:

- **Reserving an `available` tool?** `409`: borrow it instead. A reservation needs the tool `on_loan` or `reserved`.
- **Reserving a tool the member already holds?** `409`.
- **Queueing twice for the same tool?** `409`, including while their reservation is the ready one.
- **Does the waitlist list the ready reservation?** Yes, first, until that member borrows the tool.
- **Cancelling a reservation?** Not possible.

## Step 3: due dates, overdue and fees

| Request | Success | Errors |
|---|---|---|
| `PUT /api/clock` `{today}` (`YYYY-MM-DD`) | `200`; the app's date is now `today` | `422` not an ISO date |
| `GET /api/members/{id}/fees` | `200 {total_eur}` | `404` unknown member |

A loan made on day D is due on day D+7 and is overdue from day D+8. It costs €1 for each day past the due date, capped at €20 per loan. The page marks an overdue tool with the word `overdue` in its row.

Settled:

- **The date before the first `PUT`?** The machine's current date.
- **May the clock go back?** The request is accepted, and what follows is not tested: the judge only moves it forward.
- **Is `overdue` a status?** No. The tool stays `on_loan`.
- **Fees after a return?** They stay as they were on the day of return. Nothing pays them off.
- **What is `total_eur`?** The sum over all the member's loans, open and returned. The cap is per loan, so the total may pass €20.
- **Do fees block borrowing or reserving?** No.

## Step 4: damage and repair

| Request | Success | Errors |
|---|---|---|
| `POST /api/tools/{id}/damage` | `200`; `available` or `reserved` becomes `damaged` | `404` unknown tool; `409` any other status |
| `POST /api/tools/{id}/repair-start` | `200`; `damaged` becomes `under_repair` | `404` unknown tool; `409` any other status |
| `POST /api/tools/{id}/repair-done` | `200`; `under_repair` becomes `available`, or `reserved` when the waitlist is not empty | `404` unknown tool; `409` any other status |
| `POST /api/loans/{id}/return` `{damaged}` | `200`; with `damaged: true` the tool becomes `damaged` | as in step 1 |

While a tool is `damaged` or `under_repair`, a loan or a new reservation for it gets `409`.

Settled:

- **Is the return body required?** No. No body, `{}` and `damaged: false` are a normal return.
- **Damage reported on a tool that is `on_loan`?** `409` on `/damage`: it is reported on return.
- **What happens to the waitlist?** It is kept, in order, and `GET .../waitlist` still lists it. After `repair-done` the first member holds the ready reservation.
- **Late fees on a damaged return?** They apply as usual. There is no damage charge.

## Step 5: member tiers and deposits

| Request | Success | Errors |
|---|---|---|
| `GET /api/members/{id}` | `200 {tier, active_loans, deposit_held_eur}` | `404` unknown member |

- `tier` is `basic` or `plus`. `active_loans` is the number of the member's loans not yet returned.
- A `basic` member may hold 1 active loan, a `plus` member 3. A loan beyond the limit gets `409`.
- A tool worth **more than** €100 holds a €20 deposit from a `basic` member. It is released on return.
- The page also lists every member with their name, tier and deposit held.

Settled:

- **A tool worth exactly €100?** No deposit.
- **A `plus` member's deposit?** Always 0.
- **Do reservations count towards the limit?** No. A member at the limit may reserve.
- **A member at the limit borrows the tool reserved for them?** `409`. The reservation stays.
- **A damaged return?** The deposit is released all the same.

## Step 6: the rules change

No new endpoints.

- A ready reservation **expires 48 hours after the tool frees up**, measured on the app's clock. A tool that frees up on day D can be borrowed by that member on D and D+1; from D+2 the reservation has expired.
- An expired reservation leaves the waitlist and the next one becomes ready. When nobody is left, the tool is `available`.
- The waitlist puts `plus` members before `basic` members, then first come, first served.

Settled:

- **Does a new `plus` member overtake a ready reservation?** No. The ready one keeps first place until it is borrowed or expires; the order applies to those still waiting.
- **When do the next member's 48 hours start?** The day the previous reservation expired, not the day someone looked. If the clock jumps from D to D+4, the first reservation expired on D+2, the second on D+4, and the third is ready.
- **Damage while a reservation is ready?** It keeps first place, no time runs during damage and repair, and its 48 hours start again on the `repair-done` day.
- **May a member whose reservation expired reserve again?** Yes, at the back of their tier.
- **When does expiry show?** On every read and action: the tool, the page, the waitlist and a loan request.

## Step 7: a bug from the field

No new endpoints. The field scenario is: reserve, let the reservation expire, damage, repair. After it, and at any other moment, the page, `GET /api/tools/{id}` and a loan request must agree:

| Status shown by the page and the API | What `POST /api/loans` does |
|---|---|
| `available` | `201` for any member within their limit |
| `reserved` | `201` for the first member in the waitlist (within their limit), `409` for anyone else |
| `on_loan`, `damaged`, `under_repair` | `409` |

## Writing judge tests for earlier steps

The judge runs each step's tests again at every later step, so a test of an earlier step must still hold under the later rules:

- Give a `basic` member at most one active loan at a time (the step 5 limit).
- In a waitlist test, queue members of the same tier, or `plus` before `basic` (the step 6 order).
- Borrow a ready reservation before moving the clock 2 days or more (the step 6 expiry).
