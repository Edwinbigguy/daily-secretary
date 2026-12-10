# Writing without corrupting anything

A ledger is only useful if a month of entries survives a month of edits. The failure mode is not "the write failed" — it is "the write succeeded and quietly erased three other items".

Every write follows the same five steps.

## 1. Locate

- Take the date from the user or from the clock. Never from memory.
- Read `A1:D1`, confirm the header. If it is not `Date / Day / Day plan / Week plan`, stop and ask.
- Scan column `A` from row 2 to the last row with a value. Match the date **as text**, `2026-12-14`, not `12/14`.
- Exactly one match is a hit. Zero matches: say the date is not in the grid, report the range the grid actually covers, do not insert a row yourself. Two matches: ask which one.
- Confirm column `B` agrees with the weekday. If it does not, the row is misaligned — go back to the scan.
- Record the address, `C15` or `D15`, and use that address for the write.
- For a week block, read the merge ranges, find the block containing the row, and use its **top-left** cell. Read and write the whole block through that one cell.

## 2. Re-read

Read the cell again immediately before writing. Not a copy from the start of the conversation — the file again. Somebody may have edited it on a phone, in Excel, or through another agent. A stale copy plus a whole-cell write equals data loss.

## 3. Splice

- Day cell: split on `item_separator`. Drop empty fragments.
- Week cell: split on newlines, then strip a trailing separator from each line.
- Find the one entry to change. If the match is exact on the name, good. If it is a substring match and hits two entries, ask.
- Replace, delete, or append **that entry only**. Every other entry keeps its text, its order, its punctuation, its marker.

## 4. Write the whole cell

Spreadsheets have no "change one character" operation that is safe across clients; the cell is the unit. So rebuild the full string — with every untouched entry exactly as read — and assign it.

For a week cell, rebuild every line with its trailing separator. For a day cell, rebuild the single line with separators between entries and none at the end.

## 5. Read back and compare

Reopen the file and compare:

- the changed entry is what you intended;
- every other entry is character-for-character identical;
- the entry count is the one you expect (`before − removed + added`).

If anything differs, stop. Do not retry with an adjusted offset, do not write a "fix" on top. Report what you expected and what you found.

`scripts/ledger.py` performs steps 4 and 5 in one operation: it saves to a temporary file, reopens that file, compares every expected cell, and only then replaces the original. A mismatch leaves the original untouched.

## The probe

Once per session, before the first write into `Schedule`, prove that your addressing works:

1. Find a spare column on the target row (column `E` is left blank for this).
2. Write a token such as `probe-1042`.
3. Read it back. Same address, same value.
4. Clear it. Read back empty.

If the probe lands in the wrong place, re-locate and try once more. If it lands wrong twice, stop and tell the user exactly what you wrote and what came back. Never compensate with a guessed offset.

Do not probe the `Tracker`. It has no spare rows — a probe there creates a real item. Verify tracker writes by reading the row back instead.

## Multiple changes

One command per cell. If a request touches four cells, that is four verified writes, in a stated order. Never batch a block rewrite to save time.

If a change spans cells (a move touches two), the tool commits both and verifies both together, so a partial move cannot survive.

## Reporting the write

Say what changed in terms of the ledger, not the API:

> Moved "chase the supplier" from Monday to Tuesday. Monday now has 2 items, Tuesday 3.

Not:

> Called update_cell on C2 and C3.

## When the user contradicts the ledger

If the user says something is done but the cell says otherwise, believe the user about reality and the ledger about history: fix the cell, and if the discrepancy matters (a whole day missing), say what you found. Do not silently reconcile.

## Multi-agent and phone editing

The same file may be open elsewhere. Consequences:

- Always re-read before writing (step 2 exists for this).
- Never hold a workbook open across a long conversation; reload for each command.
- If a write fails because the file is locked, wait and retry once, then report. Do not write to a copy — the copy will diverge.
- If the file is in cloud sync (OneDrive, Drive, Feishu), a conflicting copy may appear. Never merge copies yourself; ask the user which one is current.
