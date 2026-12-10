<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.svg">
  <img src="assets/banner.svg" alt="Daily Secretary — a day-by-day ledger your agent keeps in Excel" width="100%">
</picture>

# Daily Secretary

**An agent skill that keeps a ledger, not a plan.**

Your assistant can generate a beautiful schedule in four seconds. Then the day happens. By evening the plan is fiction, and tomorrow it starts from zero again — because nothing recorded what actually occurred.

Daily Secretary writes to an Excel workbook instead: one cell per day, one cell per week, one row per long-running item. Three markers record what really happened. The next plan is built from that record, not from good intentions.

```
2026-12-14  Mon   MTG-9:30 vendor call;[x] Send the invoice;[~] Fix Q3 report
2026-12-15  Tue   [x] Fix Q3 report;Chase the supplier
```

## The idea in one table

| | A planner | A ledger |
| --- | --- | --- |
| Output | a schedule | a schedule **and** its outcome |
| Tomorrow starts from | an empty page | yesterday's residue |
| Slipping work | silently disappears | leaves `[~]` behind, visibly |
| Who owns the truth | the tool | the file |

Planners are write-only. This one is read-write.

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

Not nostalgia — it is the only carrier that satisfies all four constraints at once:

- **Everyone already has it.** Excel, Sheets, Numbers, WPS, Feishu. No account, no API key, no connector to authorise.
- **The cell is the atomic unit.** One cell, one commit, one read-back check. A database would be cleaner and unusable for a human at 8am on a phone.
- **A human can always take over.** Stop using the agent, open the file, keep working. The ledger is not hostage to the tool.
- **It diffs.** Every change is text in a versionable file, not state inside someone's product.

## Quick start

1. **Copy the workbook.** [`assets/daily-secretary-ledger.xlsx`](assets/daily-secretary-ledger.xlsx) — 20 weeks pre-built, empty, with a `Setup` sheet and a `How to use` sheet.
2. **Install the skill** (below), and point it at the file.
3. **Say something normal.**

```
Plan my day.
Q3 report is done. The supplier still hasn't replied — push that to tomorrow.
Track the vendor integration, next step is sending them the test plan.
How did today actually go?
```

## Install

Via [skills.sh](https://skills.sh):

```bash
npx skills add Edwinbigguy/daily-secretary
```

Manually: clone this repository into the skills directory your client reads, keeping `SKILL.md` at the root of the folder. The folder name must stay `daily-secretary` — the skill's `name` field and its directory have to match.

If the client cannot run Python, the skill still works: it falls back to driving the spreadsheet through whatever spreadsheet tool the client has, following the same read-verify-write rules. Python plus `openpyxl` just makes the writes safer.

## What it refuses to do

The rules are the product. These are deliberate refusals:

- **It will not fill your day to look busy.** Six hours is a ceiling, not a quota. A light day is reported as light.
- **It will not drop work to make things fit.** It reports the overflow and asks which item gives way.
- **It will not invent a time, a duration, or a deadline.** Unknown meeting length: one hour, stated as an assumption.
- **It will not create a tracker row you did not ask for.** "Follow up on this" is a schedule entry, not a project.
- **It will not quietly rewrite a cell.** Every write re-reads, splices one entry, writes the cell, then reopens the file and compares — and refuses to save if anything else moved.

## What is in the box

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
