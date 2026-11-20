# Critic loop: tubeless post

A worked run, written by hand to show the format. Input: the no-ai-slop edit of
`draft-sloppy.md`, before the last two fixes that produced `draft-clean.md`. Only the lines that
differ from `draft-clean.md` are shown.

```
First line (v0): "Tubeless can save you a lot of flats if you ride in the right places."
Last line (v0):  "Thinking about going tubeless? Come in and talk to us."
```

## Pass 1 of 3

Step 0: anyone could have written the first line (no ticket, no number), so Hook and Economy start
one point down. One takeaway: "worth it when you get a flat a month". The last line is a generic
call to action.

| Dimension | Score | Bar | Evidence |
|---|---|---|---|
| Hook | 6 | 8 (first line 9) | "Tubeless can save you a lot of flats if you ride in the right places." Vague: how many, where. |
| Factual | 9 | 8 | Prices and intervals are the shop's own. "about 2015" is marked as approximate. |
| Economy | 8 | 8 | Passes. Every paragraph carries a number or a condition. |
| Reader path | 2 | 3/5 | "Come in and talk to us." No condition, no step the reader can take alone. |
| Slop-free | pass | pass | `slop_grep.py` exit 0; reading half: one rhetorical question in the last line. |

Fixing the lowest, Reader path, last line only:

```
If you get one flat a year, keep your tubes. If you get one a month, bring the bike in and we
will look at the rims.
```

Result: RETRY (Hook still under its bar).

## Pass 2 of 3

| Dimension | Score | Bar | Evidence |
|---|---|---|---|
| Hook | 6 | 8 (first line 9) | Unchanged first line. |
| Factual | 9 | 8 | Unchanged. |
| Economy | 8 | 8 | Unchanged. |
| Reader path | 4 | 3/5 | A condition and a step: "If you get one a month, bring the bike in". |
| Slop-free | pass | pass | The rhetorical question is gone. |

Fixing Hook, first line only. The owner's signature move is a ticket, so the fix uses ticket 241
from the shop log instead of inventing a number:

```
Ticket 241: a courier with four flats in a month, all thorns, all on the same commute along the
canal path.
```

Result: RETRY (re-score to confirm).

## Pass 3 of 3

| Dimension | Score | Bar | Evidence |
|---|---|---|---|
| Hook | 9 | 8 (first line 9) | "Ticket 241: a courier with four flats in a month, all thorns" |
| Factual | 9 | 8 | Ticket 241 is in the shop log (the gate flags it as `no-source`; the writer confirms it). |
| Economy | 8 | 8 | Unchanged. |
| Reader path | 4 | 3/5 | Unchanged. |
| Slop-free | pass | pass | `slop_grep.py draft-clean.md` exit 0, score 84/100. |

Result: PASS. Next: `voice-check.md`.
