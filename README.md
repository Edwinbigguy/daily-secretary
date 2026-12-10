<p align="center">
  <a href="README.md"><img src="https://img.shields.io/badge/English-1F3864?style=flat-square" alt="English" height="26"></a>
  <a href="README.zh-CN.md"><img src="https://img.shields.io/badge/%E4%B8%AD%E6%96%87-8C99A8?style=flat-square" alt="中文" height="26"></a>
</p>

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner.svg" alt="Daily Secretary — a day-by-day ledger your agent keeps in Excel" width="100%">
</picture>

# Daily Secretary

**An AI secretary that keeps your schedule and your projects in one Excel file — and remembers what actually happened.**

## Still doing this by hand?

- Still typing tomorrow's plan into a spreadsheet, one cell at a time?
- Still updating the project tracker yourself, every Friday?
- Still scrolling through a week of chat to work out what you actually finished?

Then you already own the two things that matter: **the file**, and **the habit of keeping it**. What you don't have is someone to do the writing.

That is the job this skill takes over. You talk. It writes into the workbook you already use. No new app, no dashboard, no account.

## Why every other plan fails

An AI can produce a schedule in four seconds. Then the day happens. By evening the plan is fiction, and tomorrow starts from a blank page — because nothing ever recorded what actually occurred.

| | A planner | A ledger |
| --- | --- | --- |
| Output | a schedule | a schedule **and** its outcome |
| Tomorrow starts from | an empty page | yesterday's residue |
| Work that slipped | silently disappears | leaves `[~]` behind, visibly |
| Who owns the truth | the tool | the file |

Planners are write-only. This one is read-write.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/demo-dark.svg">
  <img src="assets/demo.svg" alt="A chat on the left, the two cells it changed on the right" width="100%">
</picture>

## Four things you can just say

| You say | What it does |
| --- | --- |
| *"Plan my day."* | Reads capacity from the `Setup` sheet (6 hours, meetings included), picks up yesterday's unfinished entries, proposes an order, then writes the cell. |
| *"Q3 report is done. The supplier never replied — push that to tomorrow."* | Marks `[x]`, moves the supplier entry to tomorrow with no marker, and leaves Monday's cell honest. |
| *"Track the vendor integration — next step is sending them the test plan."* | Opens a row in the tracker: status, next action, due date, blocker, context. |
| *"How did last week go?"* | Reads the column back: five planned, three finished, two deferred twice — and where the capacity actually went. |

No commands to memorise. No syntax to learn. It reads the workbook first, then acts, then reads back what it wrote.

## A week, read back

```
2026-12-14  Mon  MTG-9:30 vendor call;[x] Send the invoice;[~] Fix Q3 report
2026-12-15  Tue  [x] Fix Q3 report;Chase the supplier
2026-12-16  Wed  [~] Review migration plan;[-] Board deck
2026-12-17  Thu  [x] Review migration plan;1:1 with Lin
2026-12-18  Fri  Weekly close;[~] Draft Q1 targets
```

Read *down* the column instead of across. The migration plan took two days, not one. The board deck was dropped on purpose, not forgotten. Friday ended with one thing half-done — instead of five things pretending to be on track.

That read is the whole point. A plan cannot tell you this. A to-do app does not know it. Only a record does.

## Three markers, one absence

| In the cell | Meaning |
| --- | --- |
| *(nothing)* | planned, not started — the default state of anything new |
| `[~]` | opened, not finished — only on a day that was really worked |
| `[x]` | finished |
| `[-]` | dropped, by the user's decision only |

A marker records the outcome of *that day*. That single rule is why the ledger can be trusted: `[~]` cannot be faked by rescheduling, because rescheduling deletes the entry instead.

## Move is not defer

The distinction most to-do apps blur, and the one that makes a ledger worth keeping:

| The user says | Action | Old entry | New entry |
| --- | --- | --- | --- |
| "push it to tomorrow" | **move** | deleted | written, no marker |
| "didn't finish, continuing tomorrow" | **defer** | kept, marked `[~]` | written, no marker |

A move means the work never happened. A defer means half a day was spent. Collapse the two and the record lies in both directions.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/move-vs-defer-dark.svg">
  <img src="assets/move-vs-defer.svg" alt="Move deletes the old entry; defer keeps it and marks it [~]" width="100%">
</picture>

## Why Excel

Not nostalgia — it is the only carrier that satisfies four constraints at once:

- **Everyone already has it.** Excel, Google Sheets, Numbers, WPS. No account, no API key, no connector to authorise.
- **The cell is the atomic unit.** One cell, one commit, one read-back check. A database would be cleaner and unusable for a human at 8am on a phone.
- **A human can always take over.** Stop using the agent, open the file, keep working. The ledger is not hostage to the tool.
- **It diffs.** Every change is text in a versionable file, not state inside someone's product.

## What it refuses to do

The rules are the product. These are deliberate refusals:

- **It will not fill your day to look busy.** Six hours is a ceiling, not a quota. A light day is reported as light.
- **It will not drop work to make things fit.** It reports the overflow and asks which item gives way.
- **It will not invent a time, a duration, or a deadline.** Unknown meeting length: one hour, stated as an assumption.
- **It will not create a tracker row you did not ask for.** "Follow up on this" is a schedule entry, not a project.
- **It will not quietly rewrite a cell.** Every write re-reads, splices one entry, writes the cell, then reopens the file and compares — and refuses to save if anything else moved.

## Install

**1. Take the workbook.** [`assets/daily-secretary-ledger.xlsx`](assets/daily-secretary-ledger.xlsx) — 20 weeks pre-built, empty, with a `Setup` sheet and a `How to use` sheet. Save it anywhere; the agent only needs the path.

**2. Install the skill** — via [skills.sh](https://skills.sh):

```bash
npx skills add Edwinbigguy/daily-secretary
```

Or manually: clone this repository into the skills directory your client reads, keeping `SKILL.md` at the root of the folder. The folder name must stay `daily-secretary` — the skill's `name` field and its directory have to match.

**3. Say something normal.**

```
Plan my day.
Q3 report is done. The supplier still hasn't replied — push that to tomorrow.
Track the vendor integration, next step is sending them the test plan.
How did today actually go?
```

If the client cannot run Python, the skill still works: it falls back to driving the spreadsheet through whatever spreadsheet tool the client has, following the same read-verify-write rules. Python plus `openpyxl` just makes the writes safer.

## Inside the box

```
daily-secretary/
├── SKILL.md                     the skill itself
├── references/
│   ├── workbook.md              sheet layout, cell grammar, addresses
│   ├── planning.md              capacity arithmetic, ordering, edge cases
│   ├── tracker.md               the 11 columns and when to touch them
│   ├── writing.md               the read-splice-verify protocol
│   └── zh-CN.md                 中文速查
├── scripts/
│   ├── ledger.py                safe read/write CLI, enforces the protocol
│   └── make_ledger.py           builds a fresh workbook
├── assets/
│   └── daily-secretary-ledger.xlsx
└── examples/
    └── a-day.md                 one request, end to end
```

```bash
python scripts/ledger.py --book ledger.xlsx show --date today
python scripts/ledger.py --book ledger.xlsx append --date today --text "Fix Q3 report"
python scripts/ledger.py --book ledger.xlsx move --from today --match "Q3" --to tomorrow
python scripts/ledger.py --book ledger.xlsx defer --from today --match "Q3" --to tomorrow
python scripts/ledger.py --book ledger.xlsx check
```

## Make it yours

Everything opinionated lives in the `Setup` sheet: hours per day, end of day, which days count, the separator, the three markers, allowed statuses, default priority. Edit values, not key names. No code changes.

## 中文

完整中文说明见 [README.zh-CN.md](README.zh-CN.md)，规则速查见 [references/zh-CN.md](references/zh-CN.md)。

## License

MIT. Use it, fork it, sell it, rename it.
