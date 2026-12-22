On the phone, people ask about a tool and the volunteer has to hunt through the long list. Give each tool its own page.

- `GET /tools/{id}`: answers 200 with an HTML page showing the tool's name, its category, its level, its shelf, its status and its notes. Answers 404 if the tool does not exist.
- The main page links each tool to its page.
