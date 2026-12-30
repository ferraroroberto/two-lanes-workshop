# Score line

The score line is what `scripts\judge.bat N` prints first and copies to the clipboard. Participants paste it into the facilitation-suite score board, whose parser reads this format, so the format is a contract between the two repositories. Change it only together with that parser.

The line does not carry the workshop's message by itself. It counts every test alike, so it cannot say whether a lane missed a rule the request states or one nobody wrote down; the summary under it does ([judge](judge.md#the-summary)). `loc` and `statuses` describe an app's shape. More lines or a larger file is not a worse score, and [the runs](dry-run.md#the-verdict-no-difference-shown) do not show that it makes the next change harder.

```
STEP 4  A 9/22 · page 3✗ · 1,180 loc · 6 statuses
        B 22/22 · page ✓ · 540 loc · 1 status
```

## Grammar

```
score line  = "STEP " step "  A " lane newline padding "B " lane
step        = "0" … "7" | "FINAL"
padding     = spaces, as many as "STEP <step>  " is wide, so B stands under A
lane        = tests " · " middle " · " lines " loc · " statuses
tests       = passed "/" total                 (whole numbers, passed ≤ total)
middle      = "app did not start" | page
page        = "page ✓" | "page " count "✗" | "page unknown"
lines       = number with "," between thousands  (1,180)
statuses    = "1 status" | count " statuses"
```

- **tests**: the contract tests that passed, out of every test in the step's judge pack. A test that could not run counts in the total and not as passed.
- **page**: `✓` when the page agrees with the API on every tool, `N✗` when it disagrees on N tools, and `unknown` when it disagrees on none but the judge could not read some tool's status on the page. A heuristic ([judge.md](judge.md)).
- **app did not start**: the lane's app never answered, so it scores 0 and has no page check. Its lines and statuses are still measured.
- **loc**: lines of app code; **statuses**: the most spellings any one status has ([judge.md](judge.md)).

The board accepts steps 1 to 7. Step 0 and the final run print the same format, with `STEP 0` and `STEP FINAL`, but they are not pasted into the board, so the judge does not copy them. The board also accepts the two lines joined by spaces, as a phone or a chat may flatten them.

## The line as a regular expression

The gate checks generated score lines against this expression (Python, verbose mode).

```regex
^STEP\ (?:[0-7]|FINAL)\ \ A\ (?P<lane_a>
    (?P<passed_a>\d+)/(?P<total_a>\d+)
    \ ·\ (?:app\ did\ not\ start|page\ (?:✓|unknown|\d{1,3}(?:,\d{3})*✗))
    \ ·\ \d{1,3}(?:,\d{3})*\ loc
    \ ·\ (?:1\ status|(?:0|[2-9]|[1-9]\d+)\ statuses))
\n\ +B\ (?P<lane_b>
    (?P<passed_b>\d+)/(?P<total_b>\d+)
    \ ·\ (?:app\ did\ not\ start|page\ (?:✓|unknown|\d{1,3}(?:,\d{3})*✗))
    \ ·\ \d{1,3}(?:,\d{3})*\ loc
    \ ·\ (?:1\ status|(?:0|[2-9]|[1-9]\d+)\ statuses))$
```

## Examples

```
STEP 1  A 4/6 · page ✓ · 210 loc · 2 statuses
        B 6/6 · page ✓ · 190 loc · 1 status

STEP 3  A 0/14 · app did not start · 812 loc · 3 statuses
        B 14/14 · page unknown · 402 loc · 1 status

STEP FINAL  A 23/41 · page 5✗ · 2,304 loc · 7 statuses
            B 41/41 · page ✓ · 655 loc · 1 status
```
