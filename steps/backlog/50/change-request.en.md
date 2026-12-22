Lending the camping kit tool by tool is a mess. Let it be lent whole, in one go.

- `POST /api/kits/{id}/loans` with `{member_id}`: answers 201 with `{loan_ids}`, one loan per tool in the kit. Answers 404 if the kit or the member does not exist, and 409 if any of its tools cannot be lent to that member.
- When it answers 409, none of them is lent.
