# Answer card, step 1

- A loan that works answers 201 with `{loan_id}`. A return that works answers 200.
- A tool, member or loan that does not exist: 404.
- Borrowing a tool that is not `available`, even one that member already holds: 409. Returning a loan already returned: 409.
- A missing field or a wrong type: 422. When more than one error applies, 422 first, then 404, then 409.
- A refused request changes nothing.
- A member may hold as many tools as they like (for now).
- Anyone may return a loan: the request names no member.
