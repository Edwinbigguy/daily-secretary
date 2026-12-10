# The workbook, cell by cell

Everything here describes one file. If the user keeps the ledger in a spreadsheet that is not Excel (Sheets, Numbers, WPS, Feishu), the structure is identical; only the API you use to read and write changes.

## Sheet order

1. `Schedule` — the day grid
2. `Tracker` — long-running items
3. `Setup` — settings read by the agent
4. `How to use` — the same rules, for a human

Sheet names are load-bearing: `scripts/ledger.py` looks for them. If a user renames a sheet, rename it back or use `--book` plus manual addressing.

## Setup

Two columns of key/value, one row per setting. Read this before planning; do not hardcode the defaults.

| Setting | Default | Effect |
| --- | --- | --- |
| `capacity_hours_per_day` | `6` | The ceiling. Not a target. |
| `workday_end` | `18:00` | Past this, planning today is overtime. |
| `workdays` | `Mon,Tue,Wed,Thu,Fri` | Other days are overtime. |
| `item_separator` | `;` | Separates entries inside one cell. |
| `meeting_prefix` | `MTG-` | Prefix every meeting gets. |
| `marker_partial` | `[~]` | Started, not finished. |
| `marker_done` | `[x]` | Finished. |
| `marker_void` | `[-]` | Dropped. |
| `default_meeting_hours` | `1` | Used when the length is unknown. |
| `default_priority` | `Medium` | Applied when unstated. |
| `tracker_statuses` | `Not started;In progress;Done;Dropped` | The only legal values. |
| `tracker_priorities` | `Low;Medium;High` | The only legal values. |
| `date_format` | `YYYY-MM-DD` | Column A is text in this form. |

If a value is blank, fall back to the default. If a value is unreadable, ask rather than guess.

## Schedule

```
      A            B       C                          D
1   Date         Day     Day plan                   Week plan
2   2026-12-14   Mon     MTG-9:30 vendor call;      Review migration plan;
                          Fix Q3 report             Clean up backlog;
3   2026-12-15   Tue     ...
```

- Row 1 is the header. Verify it reads `Date / Day / Day plan / Week plan`; if not, stop and ask.
- Row 2 onward is one row per calendar day, seven rows per week, no gaps. The grid is pre-built for a fixed number of weeks. The real end is the last row that has a date in `A`, not the last formatted row.
- `A` is a **text** date, `2026-12-14`. Text, not a date value: it survives locale changes, CSV round-trips, and phone edits.
- `B` is a three-letter weekday. It is a cross-check, not a source of truth. If `A` and `B` disagree, the row is misaligned — re-locate instead of writing.
- `C` is one cell per day, one line, entries separated by `;`, no line breaks.
- `D` is merged over the seven rows of the week. Only the top-left cell holds a value; the other six read as empty even when the block is full. Never write into a non-top-left cell of a merged block, and never infer block boundaries from "every 7 rows" — read the merge ranges.

Weekends are shaded. Shading carries no meaning; do not treat a shaded row as unavailable.

## Cell grammar

One entry, in order:

```
[marker] [MTG-time] name
```

- **marker** — empty, `[~]`, `[x]`, `[-]`. Empty is a real state: planned, not started.
- **name** — the thing, not the method. `Fix the Q3 report`, not `open the file, export the numbers, rebuild the chart`. If eight words do it, use eight. If twenty are needed, use twenty.
- **meetings** — always prefixed, `MTG-9:30 vendor call`, `MTG-weekly sync`. If the user gave a time, keep it. If not, write only the subject; never invent a time.

No bold, no colour, no numbering, no checkboxes. The marker is the only decoration.

### Day cell

```
MTG-9:30 vendor call;Fix Q3 report;[x] Send the invoice
```

One line. Separator between entries, not after the last one.

### Week cell

```
Review migration plan;
Clean up backlog;
[~] Draft the board update;
```

One entry per line, each line ending with the separator. This is the only difference from a day cell; it keeps the block readable when it grows to ten items.

When writing a week cell back, preserve the trailing separator on every line, including the last. Removing it makes the next append concatenate two items into one.

### Appending safely

- If the cell ends without the separator, add one before appending, or the new item fuses with the old.
- If the cell is empty, write the item bare — no leading separator.
- If the item is already there, do not add it twice. Say it is already there.
- Append at the end. Never insert in the middle, never sort.

## Addresses

Every write is addressed `Sheet!Cell`, for example `Schedule!C15`. Use the address you resolved in this turn. Do not carry an address across turns: rows are added, blocks are re-merged, files get edited on phones.

## When the file has been restructured

If the header row moved, the week blocks are not merged, or the date column is not in `A`:

1. Read the first three rows and describe what you actually see.
2. Ask whether to adapt or to rebuild from `scripts/make_ledger.py`.
3. Never write into a layout you have not confirmed.

`ledger.py check` reports weekday mismatches, week blocks that do not span seven rows, rows outside any block, duplicate IDs, and illegal status values. Run it after any manual editing.
