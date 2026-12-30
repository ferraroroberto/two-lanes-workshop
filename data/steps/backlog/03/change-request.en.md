Members browse by kind of tool. Every tool gets a `category`, one of `garden`, `workshop`, `outdoors` and `home`, and the list can be filtered by it.

- The tools in the seed data: `workshop` for the cordless drill, circular saw, tile cutter and stud finder; `garden` for the pressure washer, hedge trimmer and wheelbarrow; `outdoors` for the family tent and camping stove; `home` for the ladder, projector and sewing machine.
- `GET /api/tools` and `GET /api/tools/{id}` include `category`.
- `GET /api/tools?category=<category>`: answers 200 with only the tools of that category. Answers 422 for any other word.
- The page shows each tool's category in its row.
