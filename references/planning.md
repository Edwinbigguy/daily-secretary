# Planning a day

## The arithmetic

Two different numbers. Do not mix them.

- **Scheduled load** = everything written in today's cell, finished or not. Compare it to capacity to see whether the day was already over-committed.
- **Remaining room** = capacity − hours already finished today − hours still scheduled today. This is what you can still add.

A dropped item costs nothing. Remove it from both sums.

Estimate before you report:

| Work | Estimate |
| --- | --- |
| A meeting with a known length | that length |
| A meeting with no stated length | `default_meeting_hours` (1h), and say it is an assumption |
| A single action, one person, one pass | 0.5–1h |
| Work needing several passes, or a reply from someone | 2–4h |
| Work with an unknown dependency | estimate the part you control, name the dependency |

Add the estimates, compare to capacity, and report the total with the plan. If the user states a real duration, use theirs and correct the total.

## Four piles, in this order

1. **Fixed today** — what is already in today's cell. Keep all of it. Do not re-derive it, do not add a second copy from another pile.
2. **Carry-over** — unfinished items from the previous days, most recent first. Each one gets re-judged: still worth doing today? Still first in line? An item that has sat for two weeks is settled, not urgent — leave it, do not resurface it.
3. **This week** — the week block. Fill the remaining room; whatever does not fit stays in the block. That block *is* the backlog, there is no separate pool.
4. **Tracked items** — rows with a `Next action`, status `Not started` or `In progress`. Take them in priority order, then deadline order.

Stop when the room is gone or the piles are empty. A full day holds one or two new items, not five.

## Rules that resolve the common conflicts

- **One item, one place.** If something appears in both the day cell and the week cell, it is one item. Delete the week copy, keep the day copy. This also applies at the moment of planning: pulling an item out of the week block deletes it from the block.
- **Same item on several days** is one item; take the most recent state. Three consecutive appearances without a `[x]` means either a daily routine (leave it alone, keep scheduling it) or something stuck (ask once: blocked, or no longer needed?).
- **Deadline today or tomorrow** goes in even if the day overflows. Say the overrun. Ask what to drop, do not drop it yourself.
- **Prerequisite missing** — `Progress` or `Context` says you are waiting on X. Do not schedule it. Say "waiting on X".
- **Friday does not fit** — roll to Monday and write it into Monday's cell. Never leave it in the week block: the block is one week wide and disappears when the week turns.
- **Late in the day** — planning today after `workday_end` is overtime. Plan by "finish as fast as possible" instead of "finish before the end of the day", and mention it once.
- **Weekend** — not planned by default. If asked, plan it, call it overtime, move on.
- **Holiday that is worked** — a normal working day.

## Ordering

The order you report is the order of execution. It is independent of cell order.

1. **Unblock others first.** If someone else is waiting, that action goes first.
2. **Send asks early.** Anything waiting on a reply starts with the message, then you work on something else while it bounces.
3. **Deadlines, nearest first.**
4. **Heavy work in the first half**, small work in the gaps.
5. **Dependencies in sequence**, never in parallel by accident.

Report it as a numbered list with hours, then one line of arithmetic:

```
Today: 3 items, ~5.5h of 6h
  1. Q3 report — due Friday, cannot slip again (3h)
  2. Vendor integration — half done yesterday, continue (1.5h)
  3. Chase the supplier — blocking them, send the ask first (1h)

Pulled 1 item out of this week's block (chase the supplier), 9 left there.
Data check was not scheduled; there is room tomorrow.
```

## The end-of-day review

When asked "how did today go", report three things and nothing else:

1. **Done** — items marked `[x]` on today's row only. Old rows marked in the same sweep are not counted again.
2. **Not done** — what is left, where each one is stuck, how much longer it needs.
3. **Time** — remaining room versus the estimate for what is left. The difference is either slack or a shortfall; say which.

Then one recommendation, and wait:

```
4 items today, ~7h; 1 done (1h), 3 left at ~6h
5h of room left, 1h short
Suggest moving "chase the supplier" to tomorrow — the numbers arrive in the morning anyway
```

If it fits, say it fits and recommend nothing.

## Adding work mid-day

Estimate, add, recompute, report. If it overflows, say by how much and ask which item gives way. Do not pre-emptively move something out to make space: the user added work to be done, and which item loses is their call.

## When the day is genuinely empty

Say the day is light. Offer one or two optional items — from the week block or a tracked `Next action` — and stop. Do not fill a quiet day to look productive. Capacity is a ceiling; idle time is a legitimate outcome.
