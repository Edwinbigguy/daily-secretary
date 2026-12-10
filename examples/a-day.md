# One day, end to end

A worked example. Nothing here is real; the names are placeholders.

## Monday 09:04 — "plan my day"

**Read.** `show --date 2026-12-14` returns:

```
DAY PLAN (1)
  MTG-9:30 vendor call
WEEK PLAN (3)
  Review migration plan;
  Clean up backlog;
  Draft the board update;
CARRY-OVER, last 14 days (1)
  2026-12-11  [~] Fix Q3 report
TRACKER OPEN (1)
  #1  Vendor API test  [In progress | High | due 2026-12-18]  next: Send the test plan
CAPACITY  6 h/day, ends 18:00
```

**Decide.** Fixed: the 9:30 call (1h). Carry-over: the Q3 report, still open from Friday, due this Friday (3h). Tracked: send the test plan, which unblocks the vendor (0.5h). Total 4.5h of 6h. One hour of room left — the week block's "draft the board update" is not urgent and does not fit comfortably, so it stays.

**Report.**

```
Today: 3 items, ~4.5h of 6h
  1. Send the test plan — vendor is blocked on it, do this before the call (0.5h)
  2. MTG-9:30 vendor call (1h)
  3. Fix Q3 report — carried from Friday, due this Friday (3h)

1.5h of room left. Board update stays in the week block.
```

**Write** — after a yes:

```bash
ledger.py append --date 2026-12-14 --text "Send the test plan"
ledger.py append --date 2026-12-14 --text "Fix Q3 report"
```

Note what the second command does *not* do: it does not copy the `[~]`. The item was carried to a new day, so the new entry is unmarked. Friday keeps its `[~]` — that is the record of Friday.

```
2026-12-11  Fri   [~] Fix Q3 report
2026-12-14  Mon   MTG-9:30 vendor call;Send the test plan;Fix Q3 report
```

## Monday 14:20 — "vendor call done, and finance still hasn't sent the numbers"

Two statements, two different actions.

**Done.** `mark --date today --match "vendor call" --state done`

```
2026-12-14  Mon   [x] MTG-9:30 vendor call;Send the test plan;Fix Q3 report
```

**A blocker, not a task.** Finance owes the numbers, and the Q3 report cannot finish without them. That is new information about an existing item, not a new item — so it goes into the tracker's `Context`, and the report's next action changes.

```bash
ledger.py track update --id 2 --progress "finance has not sent the numbers, asked twice"
```

If #2 did not exist and the user said "track this", a row would be created instead. They did not, so nothing is created.

## Monday 17:40 — "push the Q3 report to tomorrow"

A move, not a defer. The report was never opened today.

```bash
ledger.py move --from 2026-12-14 --match "Q3 report" --to 2026-12-15
```

```
2026-12-14  Mon   [x] MTG-9:30 vendor call;Send the test plan
2026-12-15  Tue   Fix Q3 report
```

The wrong version of this, which a planner-shaped assistant produces, is:

```
2026-12-14  Mon   [x] MTG-9:30 vendor call;Send the test plan;[~] Fix Q3 report
2026-12-15  Tue   Fix Q3 report
```

That claims three hours were spent on a report nobody opened. By Thursday the ledger is worthless, because the user can no longer tell a real half-day from a postponed one.

## Tuesday 09:02 — "didn't finish the report, continuing today"

Same words as yesterday's "push", opposite meaning.

```bash
ledger.py defer --from 2026-12-15 --match "Q3 report" --to 2026-12-16
```

```
2026-12-15  Tue   [~] Fix Q3 report
2026-12-16  Wed   Fix Q3 report
```

Both entries stay. Read down the column on Friday and the story is visible: Friday tried, Tuesday tried, Wednesday tried. Three days on one report is a fact the user needs, and no dashboard was required to surface it.

## Friday 18:10 — "how did the week actually go"

```bash
ledger.py show --date 2026-12-18 --days-back 7
```

The answer is read, not computed from memory:

- 11 entries scheduled across the week
- 7 marked `[x]`
- 2 marked `[~]`, both the Q3 report
- 1 moved twice
- 1 dropped by the user on Thursday

And one observation worth saying out loud: the report slipped three days while its deadline did not move. That is a capacity problem, not a discipline problem, and the ledger is what makes the difference visible.
