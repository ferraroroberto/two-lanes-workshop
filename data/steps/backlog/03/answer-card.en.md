# Answer card, request 3

- The four categories are `garden`, `workshop`, `outdoors` and `home`; the request gives each seed tool's.
- `GET /api/tools?category=garden` answers 200 with only that category's tools, in id order; 422 for any other word.
- Without `category`, the list is every tool, as before.
- The category is spelled in lower case, in the API and on the page.
