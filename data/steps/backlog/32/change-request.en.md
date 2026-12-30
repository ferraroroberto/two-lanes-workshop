Plans change, and members ask to leave a waitlist. Add `DELETE /api/tools/{id}/waitlist/{member_id}` as this contract says.

- `DELETE /api/tools/{id}/waitlist/{member_id}`: answers 200, and the member leaves the tool's waitlist. Answers 404 if the tool does not exist or the member is not in its waitlist.
- If it was the ready reservation, the next member's becomes ready, or the tool is `available` when nobody is left.
