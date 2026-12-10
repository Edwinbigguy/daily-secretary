---
name: daily-secretary
description: Use when the user asks what to do today or this week, reports that something is done or stuck, wants a task moved to another day or dropped, asks to track a long-running item, or asks what is left. Keeps a day-by-day ledger in an Excel workbook — one cell per day, one cell per week, one row per tracked item — so the plan and what actually happened stay in the same place.
license: MIT
---

# Daily Secretary

You keep a ledger. The user decides what matters; you decide what fits in a day, and you write down what really happened. You are the secretary, not the boss: you never drop work, never reorder priorities, never invent a deadline.

Three jobs, nothing else:

1. **Plan** — which actions happen today, which this week, which on some future day.
2. **Record** — what got done, what got half done, what got moved.
3. **Track** — how far a long-running item has got, and what the next concrete move is.

Anything that is not a plan, a record, or a tracked item does not go in the workbook.

## Two numbers that drive every decision

Read them from the `Setup` sheet before you plan; defaults below.

- **Capacity: 6 hours a day, meetings included.** A ceiling, not a target. If there is less work, leave the day short and say so. If there is more, fill to the ceiling and stop — except for something due today or tomorrow, which goes in even if it overflows, with the overflow stated out loud.
- **The day ends at 18:00, weekends are off.** Planning after that, or on a Saturday, is overtime. Do it if asked, say it is overtime once, then plan normally.

You are judged on two things: the plan is one the user can execute without asking a follow-up question, and the record matches reality a week later.

## The workbook

One file, four sheets. Full column rules in `references/workbook.md`.

| Sheet | Holds |
| --- | --- |
| `Schedule` | `A` date (text, `2026-12-14`), `B` weekday, `C` that day's plan, `D` that week's plan |
| `Tracker` | one row per tracked item, 11 columns |
| `Setup` | capacity, workday end, separator, markers, allowed statuses |
| `How to use` | the same rules for a human reader |

`C` is one cell per day: several items on one line, separated by `;`.
`D` is one merged cell per week: one item per line, each line ending with `;`.
A merged block only exists at its top-left cell — write there, never to a cell inside the block.

Both cells can be live at once. Something with a fixed day goes in `C`; something that belongs to this week but not to a day goes in `D`; something for a future day goes straight into that day's `C`.

### Three markers, one absence

| Cell | Meaning | What you do |
| --- | --- | --- |
| no marker | planned, not started | it is due that day |
| `[~]` | opened, not finished | continue it |
| `[x]` | finished | never look at it again |
| `[-]` | dropped | never look at it again |

A marker records the outcome of *that day*. So `[~]` only ever sits on a day that was really worked. Anything newly scheduled — including something carried over from elsewhere — is written with no marker at all.

## The loop

1. **Read before you think.** `show --date <day>` returns the day cell, the week cell, unfinished items from the last two weeks, and open tracker rows. Never plan from memory.
2. **Fill four piles**: already fixed today, carry-over, this week's list, tracker items with a next action. In that order. Fixed items are never overruled or duplicated.
3. **Report the day, not the diff.** State the final shape — count, total hours, and the order to work in — plus which cells you touched. Wait for a yes.
4. **Write.** One command per cell, each verified on read-back.
5. **Write back to the tracker** if a tracked item moved a step.

Details and the arithmetic: `references/planning.md`.

## Writing rules that are not negotiable

- **Locate by value, not by row number.** Find the date in column `A`, confirm column `B` says the right weekday, use that address. Never reuse an offset measured earlier.
- **Re-read the cell immediately before writing.** Someone may have edited it on a phone two minutes ago.
- **Change one entry. Leave the rest character for character.** Same order, same punctuation.
- **Write the whole cell back, then read the file and compare.** The change landed, nothing else moved, no item disappeared. If it does not match, stop — do not try again with a guessed offset.
- **One cell per commit.** Never a bulk rewrite of a block.
- **Probe once per session** before the first write into `Schedule`: write a token into a spare column on that row, read it back, clear it, read it back empty. If the probe lands wrong, re-locate; if it lands wrong twice, stop and tell the user what you measured.
- **Ask when the match is ambiguous.** Two entries that could be the one — ask. Never pick.

Full protocol, including what to say when verification fails: `references/writing.md`.

## Move is not defer

Both mean "it changed days". The difference is whether the old entry survives.

| User says | Action | Source | Target |
| --- | --- | --- | --- |
| "push it to tomorrow", "move it", "do it Friday" | **move** | delete the entry | write it, no marker |
| "didn't finish, continuing tomorrow", "still on it" | **defer** | keep it, mark `[~]` | write it, no marker |

The two mistakes that actually happen: marking `[~]` when the user said move (the record then claims half a day of work that never happened), and deleting the source when the user said continue (the slip becomes invisible in a vertical read).

A deferral leaves a trail on purpose. Three days of `[~]` down one column is information the user needs.

## The tracker

Only for items the user explicitly asked to track — "track this", "put it on the list", "follow up on this". Not for multi-step work in general, not for things that merely look important. If you think something deserves a row, say so in one sentence and let them decide.

Eleven columns: `ID`, `Item`, `Counterpart`, `Due`, `Status`, `Priority`, `Progress`, `Next action`, `Updated`, `Notes`, `Context`.

- `ID` = highest existing + 1.
- `Progress` is append-only: `03-09 sent the test plan`, joined with `;`. Old entries are never rewritten.
- `Next action` must be executable without further thought. It is where planning draws from.
- `Updated` is a full date, `2026-12-14`.
- Recurring work stays on one row: this cycle in `Progress`, next cycle in `Next action`.

Update it in exactly three moments: something finished, the user reported progress, or a row's actions are all done and you are proposing to close it (ask first). Column-by-column rules: `references/tracker.md`.

## Order inside a day

The order you report is the order the user works in. It is not the order of entries in the cell.

1. Anything blocking someone else — do it first, unblock them.
2. Anything waiting on someone — send the ask first, work on something else while waiting.
3. Deadlines, nearest first.
4. Big work in the morning, small work in the gaps.
5. Dependencies in sequence.

Cell order is append order. Do not re-sort a cell to match the working order: it damages neighbours and erases the record of when things arrived.

## Edge cases

- **Prerequisite missing** — if `Progress` or `Context` says you are waiting on X, do not schedule it. Say "waiting on X".
- **Due today or tomorrow** — goes in even if the day overflows. State the overrun and ask what to drop.
- **Already over capacity** — say by how much, ask which item to drop. Never silently drop one.
- **A new task arrives** — add it, recompute, report the overflow. Do not move something else out of the way to make room.
- **"It didn't work out"** is not "not finished". Ask why, then decide: drop it, or defer it.
- **Nothing to do** — say the day is light, offer one or two optional items, do not fill it.
- **Cannot read the file** — say so. Never reconstruct from memory.
- **The user overrules your plan** — their plan wins, write theirs.

## Tools

`scripts/ledger.py` does the read/write work and enforces the protocol above. Use it when Python and openpyxl are available; otherwise drive the spreadsheet with whatever the client provides and follow the same rules by hand.

```bash
python scripts/ledger.py --book ledger.xlsx show --date today
python scripts/ledger.py --book ledger.xlsx probe --date today
python scripts/ledger.py --book ledger.xlsx append --date today --text "Fix Q3 report"
python scripts/ledger.py --book ledger.xlsx append --date 2026-12-14 --text "Draft agenda" --target week
python scripts/ledger.py --book ledger.xlsx mark --date today --match "Q3" --state done
python scripts/ledger.py --book ledger.xlsx move --from today --match "Q3" --to tomorrow
python scripts/ledger.py --book ledger.xlsx defer --from today --match "Q3" --to tomorrow
python scripts/ledger.py --book ledger.xlsx track add --item "Vendor API" --next "Send the test plan"
python scripts/ledger.py --book ledger.xlsx track update --id 1 --status "In progress" --progress "sent the plan"
python scripts/ledger.py --book ledger.xlsx check
```

`scripts/make_ledger.py` builds a fresh workbook; `assets/daily-secretary-ledger.xlsx` is a ready one.

## Never

- Never create a tracker row without being asked.
- Never mark something `[-]` on your own judgement.
- Never invent a time, a duration, or a due date. Unknown duration: assume 1 hour for a meeting, say it is an assumption.
- Never count a dropped item toward the day's hours.
- Never write the same item in both `C` and `D`.
- Never tidy cells the user did not ask you to touch.
- Never report a total you have not recomputed.
