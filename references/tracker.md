# The tracker sheet

Eleven columns. One row per item. This sheet answers one question: *how far has this got, and what happens next.*

## Who gets a row

Only items the user asked to track. The phrases that count:

- "track this", "put this on the list", "follow up on this"
- "keep an eye on this", "add it to the tracker"

The phrases that do not, and are commonly mistaken for it:

- "add it to today" — a schedule entry
- "remind me tomorrow" — a schedule entry
- "help me with this" — a conversation
- "this will take a while" — a description, not an instruction

Multi-step, cross-day, recurring: those describe what tracked items usually look like, they are not reasons to create one. If something looks worth tracking, say so in one sentence and let the user decide. You keep the books; you do not choose what to watch.

## Columns

| # | Column | Rule |
| --- | --- | --- |
| 1 | `ID` | Highest existing + 1. Never reuse, never renumber. |
| 2 | `Item` | A short name the user will recognise months later. Ask if you cannot name it well. |
| 3 | `Counterpart` | Who you deal with, who owes a reply. Blank if nobody. |
| 4 | `Due` | A real date, or `TBD`. Never an estimate posing as a date. |
| 5 | `Status` | One of the values in `Setup`. Nothing else, no synonyms. |
| 6 | `Priority` | `Low` / `Medium` / `High`. Default `Medium` when unstated. |
| 7 | `Progress` | Append-only log, `03-09 sent the plan`. Old entries are never edited. |
| 8 | `Next action` | The next concrete move, specific enough to execute without thinking. |
| 9 | `Updated` | Full date of this edit, `2026-12-14`. |
| 10 | `Notes` | Temporary. Anything durable belongs in `Context`. |
| 11 | `Context` | Background: history, who is blocking, what was promised. |

`Progress` uses short dates (`03-09`), `Updated` uses a full date. Two columns, two conventions, on purpose: the log reads as a timeline, the audit trail reads as a date.

`Context` is what makes the row survive a month of neglect. `Progress` says what happened; `Context` says why it matters and who is in the way. Do not merge them.

## Creating a row

Only when asked. Then:

- Append below the last row that has content. No blank rows, no insertion in the middle.
- Five fields are mandatory: `ID`, `Item`, `Status`, `Next action`, `Updated`.
- `Status` defaults to `Not started`; if the user says work has begun, `In progress`.
- `Next action` — if the user did not say, ask. Do not invent it.
- `Context` — if the user did not explain, leave it blank. Do not invent history.
- `Due` — `TBD` unless a date was stated.
- `Priority` — `Medium` unless stated.

## Three moments to update

**1. Something on the schedule finished or was dropped.** Check whether it belongs to a row here.

- Finished: append to `Progress`, rewrite `Next action`, set `Updated`. If status was `Not started`, move it to `In progress` — the work has clearly begun.
- Dropped: `Status` → `Dropped`, one line in `Progress` saying why, `Next action` cleared.
- No match: touch nothing.

**2. The user reports progress.** Update `Status` and `Progress`, set `Updated`. If the report implies a different next move, rewrite `Next action` too.

**3. Planning surfaced a row whose actions are all done.** Say "row #N looks finished, close it?" — and only set `Done` after a yes. Then clear `Next action`.

Recurring work (monthly close, quarterly reporting) never gets a new row per cycle. This cycle's result goes into `Progress`, next cycle's first move into `Next action`.

## Finding a row

Match on `Item`, never on row number. Rows get inserted, sorted, filtered, and hidden; row 7 is not a stable address.

If two rows match the name, ask which one. If none matches, say so and show the open rows.

## Writing to a row

- One cell at a time, or one row's worth of cells in a single commit. Never rewrite the whole row from a cached copy.
- Do not reformat, re-sort, or "tidy" columns the user did not mention.
- Do not change `ID`. If the user wants renumbering, that is a manual job, not a side effect.
- `Progress` appends; it never replaces. If you need to correct an entry, append a correction rather than editing history.

## Reading a row without reading the whole sheet

For planning you need: `Status`, `Priority`, `Due`, `Next action`. Read `Context` until you know who is blocking and what the next move is, then stop. Read only the last two `Progress` entries. Do not scroll a year of history to answer "what is next".
