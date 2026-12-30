# API contract

What the tool library app must do at the end of each step. The judge tests this document and nothing else, and each change request states its own step's part of it, without the "Settled" answers. The step's answer card (`data/steps/NN/answer-card.{es,en}.md`) carries those too, as the person in the room gives them. Step 0 is the untouched starter in `data/starter/`.

A rule added at one step holds in every later step, unless a later step changes it.

## All steps

- **Running.** The app object is `app.main:app`, importable from the app's root folder, so it starts with `python -m uvicorn app.main:app --port <port>`. State lives in memory and resets from `app/seed.json` on every start.
- **Data.** The tools and members are those in `data/starter/app/seed.json`. Every id (tool, member, loan, reservation) is an integer. Money is whole euros.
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

- **How many tools may a member hold?** Any number (the backlog sets a limit later).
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

## Day 180: the aged apps

Steps 4 to 7 change the tool library as it aged through the backlog's 36 requests ([aging](aging.md)), not the app at the end of step 3. Each step starts from the aged app in both lanes, so a rule here holds only in its own step. The aged app's rules are the backlog's: its change requests and answer cards in `data/steps/backlog/`, which the hidden suite tests. A status is one of `available`, `on_loan`, `reserved`, `damaged`, `under_repair` or `retired`, and members are `basic` or `supporter`.

## Step 4: a longer loan for supporters

No new endpoints.

- A loan to a `supporter` member falls due 14 days after it is taken, and a renewal adds another 14.
- A `basic` member's loans stay at 7 days, and 7 more on renewal.

Settled:

- **What follows the new period?** Everything that uses the due date: the overdue report, loans due soon, late fees, the page and the member's page.
- **A period that ends on a Sunday?** Unchanged: it falls due on the Monday.
- **Loans already open?** They follow the new period too: the rule belongs to the member, not to the loan.
- **Fees and limits?** The fee per day, its cap and each tier's loan limit do not change.

## Step 5: lost tools

| Request | Success | Errors |
|---|---|---|
| `POST /api/tools/{id}/lost` | `200`; an `on_loan` tool becomes `lost` | `404` unknown tool; `409` any other status |

- The loan ends that day, and the member is charged the tool's value.
- A `lost` tool can be neither borrowed nor reserved (`409`), and moves to no other status (`409`).

Settled:

- **The loan after it?** It no longer counts as active, and it leaves the overdue report and loans due soon. Late fees stop running that day.
- **The charge?** The tool's value plus the late fees up to that day, paid like any other charge.
- **The waitlist?** It empties, as when a tool is retired.
- **Where does `lost` show?** Wherever a status does: the tool itself, the `?status=lost` filter, the library's numbers and the page.
- **The loan's record?** `returned_on` becomes that day, and a deposit no longer shows as held.
- **Editing a lost tool?** `409`, as for a retired one.

## Step 6: a bug from the desk

| Request | Success | Errors |
|---|---|---|
| `GET /members/{id}` | `200`, the member's page: each overdue loan in the list carries the word `overdue`, as on the main page | `404` unknown member |

Settled:

- **What is overdue?** The same as on the main page and in the overdue report: from the day after the due date, renewals and Sundays included.
- **A loan that falls due today?** Not overdue yet.
- **Anything else on the page?** What the member owes and each loan's due date stay as they are.

## Step 7: an inventory export

| Request | Success | Errors |
|---|---|---|
| `GET /api/reports/inventory` | `200`, a CSV file (`text/csv`): the header `id,name,category,shelf,value_eur,status`, then one line per tool | |

Settled:

- **Which tools?** Every tool, retired ones too, with its status.
- **In what order?** By `id`.
- **A tool with no shelf?** An empty `shelf` field.
- **The value and the names?** Whole euros with no sign. A name with a comma is quoted, as in any CSV.

## Writing judge tests

The judge runs Day 1's tests again on the aged apps, as part of the hidden suite, so a Day 1 test must still hold under the backlog's rules:

- Give a `basic` member at most two active loans at a time (the backlog's limit per tier).
- In a waitlist test, queue members of the same tier, or `supporter` before `basic` (the backlog's order).
- Borrow a ready reservation before moving the clock 2 days or more (the backlog's expiry).
- Keep a loan's fee past the cap, €20 at either daily rate, when the test hangs on money.

A Day 180 test holds on the aged app with its own step made, and on nothing else: its step starts from the aged app.
