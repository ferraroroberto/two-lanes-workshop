Half the phone calls are to ask what time we open. Put the opening hours on the page, and let the desk change them.

- `GET /api/hours`: answers 200 with a list of seven `{day, opens, closes}`, from `monday` to `sunday`, the times as `HH:MM`, or null on a day with no hours.
- `PUT /api/hours/{day}` with `{opens, closes}`: answers 200. Answers 404 if `day` is not a day of the week, and 422 if a field is missing, a time is not `HH:MM` or it closes before it opens.
- The page shows the opening hours.
