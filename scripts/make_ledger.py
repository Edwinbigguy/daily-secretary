#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Build the Daily Secretary ledger workbook.

Usage:
    python scripts/make_ledger.py
    python scripts/make_ledger.py --out assets/daily-secretary-ledger.xlsx
    python scripts/make_ledger.py --weeks 26 --start 2027-01-04
    python scripts/make_ledger.py --with-samples

No real data. Structure, headers, a settings sheet, and a short how-to sheet.
Requires openpyxl.
"""

import argparse
import datetime
import os
import sys

try:
    from openpyxl import Workbook
    from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
    from openpyxl.utils import get_column_letter
    from openpyxl.worksheet.datavalidation import DataValidation
except ImportError:
    print("openpyxl is required: pip install openpyxl", file=sys.stderr)
    sys.exit(1)


HEAD_FILL = PatternFill("solid", fgColor="1F3864")
HEAD_FONT = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
BODY_FONT = Font(name="Calibri", size=10)
NOTE_FONT = Font(name="Calibri", size=9, color="808080")
TITLE_FONT = Font(name="Calibri", size=14, bold=True, color="1F3864")
SUB_FONT = Font(name="Calibri", size=11, bold=True, color="1F3864")
WEEKEND_FILL = PatternFill("solid", fgColor="EEF2F8")
SETUP_FILL = PatternFill("solid", fgColor="F7F7F7")
THIN = Side(style="thin", color="BFBFBF")
BORDER = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
TOP_WRAP = Alignment(vertical="top", wrap_text=True)
CENTER = Alignment(horizontal="center", vertical="center")

WEEKDAYS = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]

SETTINGS = [
    ("capacity_hours_per_day", "6",
     "Hard ceiling for one day, meetings included. A ceiling, not a target."),
    ("workday_end", "18:00",
     "Planning work after this time is overtime. Say so, then plan anyway."),
    ("workdays", "Mon,Tue,Wed,Thu,Fri",
     "Weekend planning counts as overtime. Holidays that are worked count as normal days."),
    ("item_separator", ";",
     "Separates items inside one cell. Change it only if your item names contain it."),
    ("meeting_prefix", "MTG-",
     "Every meeting written into a cell starts with this. Makes meetings findable."),
    ("marker_partial", "[~]", "Started, not finished."),
    ("marker_done", "[x]", "Finished."),
    ("marker_void", "[-]", "Dropped or cancelled."),
    ("default_meeting_hours", "1",
     "Used when a meeting's length is unknown. Override with what the user says."),
    ("default_priority", "Medium", "Applied when the user does not state one."),
    ("tracker_statuses", "Not started;In progress;Done;Dropped", "Pick one. No other values."),
    ("tracker_priorities", "Low;Medium;High", "Pick one."),
    ("date_format", "YYYY-MM-DD", "Column A holds text in this exact form, not a real date value."),
]


def style_header(ws, ncols, row=1):
    for c in range(1, ncols + 1):
        cell = ws.cell(row=row, column=c)
        cell.fill = HEAD_FILL
        cell.font = HEAD_FONT
        cell.alignment = CENTER
        cell.border = BORDER
    ws.row_dimensions[row].height = 26
    ws.freeze_panes = ws.cell(row=row + 1, column=1)


def set_widths(ws, widths):
    for i, w in enumerate(widths, start=1):
        ws.column_dimensions[get_column_letter(i)].width = w


def build_schedule(wb, start, weeks):
    """A Date / B Day / C Day plan / D Week plan. D is merged once per week."""
    ws = wb.create_sheet("Schedule")

    headers = ["Date", "Day", "Day plan", "Week plan"]
    for i, h in enumerate(headers, start=1):
        ws.cell(row=1, column=i, value=h)
    style_header(ws, len(headers))
    set_widths(ws, [12, 7, 62, 44])

    row = 2
    for w in range(weeks):
        week_start = start + datetime.timedelta(days=7 * w)
        first_row = row
        for d in range(7):
            day = week_start + datetime.timedelta(days=d)
            ws.cell(row=row, column=1, value=day.isoformat())
            ws.cell(row=row, column=2, value=WEEKDAYS[day.weekday()])
            for c in range(1, 5):
                cell = ws.cell(row=row, column=c)
                cell.font = BODY_FONT
                cell.border = BORDER
                cell.alignment = TOP_WRAP
            if day.weekday() >= 5:
                for c in range(1, 5):
                    ws.cell(row=row, column=c).fill = WEEKEND_FILL
            ws.row_dimensions[row].height = 34
            row += 1
        ws.merge_cells(start_row=first_row, start_column=4,
                       end_row=row - 1, end_column=4)
        ws.cell(row=first_row, column=4).alignment = TOP_WRAP

    ws.cell(row=1, column=5, value="(column E onward: left blank, used as a probe cell)")
    ws.cell(row=1, column=5).font = NOTE_FONT
    return ws


def build_tracker(wb, with_samples):
    """11 columns. One row per tracked item."""
    ws = wb.create_sheet("Tracker")

    headers = ["ID", "Item", "Counterpart", "Due", "Status", "Priority",
               "Progress", "Next action", "Updated", "Notes", "Context"]
    for i, h in enumerate(headers, start=1):
        ws.cell(row=1, column=i, value=h)
    style_header(ws, len(headers))
    set_widths(ws, [6, 28, 18, 14, 12, 9, 44, 30, 12, 22, 50])

    if with_samples:
        samples = [
            [1, "EXAMPLE - vendor integration", "Vendor A", "TBD", "In progress", "Medium",
             "03-02 requirements agreed; 03-09 API test started; 03-16 waiting on their side",
             "Chase Vendor A for a test schedule", "2026-03-16",
             "delete this row",
             "EXAMPLE - background goes here: history, who is blocking, what they promised. "
             "Progress says what was done; this column says why it matters."],
            [2, "EXAMPLE - monthly close", "", "5th monthly", "Not started", "Low",
             "",
             "Run last month's numbers before the 5th", "2026-03-16",
             "recurring work stays on one row",
             "EXAMPLE - recurring items do not get a new row each cycle. "
             "Next cycle goes in Next action, this cycle goes in Progress."],
        ]
        for r, vals in enumerate(samples, start=2):
            for c, v in enumerate(vals, start=1):
                cell = ws.cell(row=r, column=c, value=v)
                cell.font = BODY_FONT
                cell.border = BORDER
                cell.alignment = TOP_WRAP
            ws.row_dimensions[r].height = 64

    dv_status = DataValidation(
        type="list", formula1='"Not started,In progress,Done,Dropped"', allow_blank=True)
    dv_prio = DataValidation(
        type="list", formula1='"Low,Medium,High"', allow_blank=True)
    ws.add_data_validation(dv_status)
    ws.add_data_validation(dv_prio)
    dv_status.add("E2:E500")
    dv_prio.add("F2:F500")
    return ws


def build_setup(wb):
    """Key/value settings the agent reads before touching anything."""
    ws = wb.create_sheet("Setup")

    for i, h in enumerate(["Setting", "Value", "What it means"], start=1):
        ws.cell(row=1, column=i, value=h)
    style_header(ws, 3)
    set_widths(ws, [26, 30, 78])

    for r, (k, v, note) in enumerate(SETTINGS, start=2):
        for c, val in enumerate([k, v, note], start=1):
            cell = ws.cell(row=r, column=c, value=val)
            cell.font = BODY_FONT
            cell.border = BORDER
            cell.alignment = TOP_WRAP
            if c <= 2:
                cell.fill = SETUP_FILL
        ws.row_dimensions[r].height = 30

    ws.cell(row=len(SETTINGS) + 3, column=1,
            value="Edit the Value column only. Names in column A are read by the skill.").font = NOTE_FONT
    return ws


def build_howto(wb):
    ws = wb.create_sheet("How to use")
    set_widths(ws, [3, 104])
    ws.sheet_view.showGridLines = False

    ws["B1"] = "Daily Secretary - ledger guide"
    ws["B1"].font = TITLE_FONT
    ws.row_dimensions[1].height = 30

    blocks = [
        ("", ""),
        ("1. Two sheets, two jobs", ""),
        ("", "Schedule answers: which action happens on which day."),
        ("", "Tracker answers: how far has one long-running item got."),
        ("", "They meet in the middle. Work finished on the Schedule is written back to the Tracker."),
        ("", ""),
        ("2. Writing the Schedule", ""),
        ("", "Column A is text (2026-12-14), one row per day, starting at row 2."),
        ("", "Column C is one cell per day. Several items in one cell, separated by \";\", on one line."),
        ("", "Column D is one cell per week, merged over the seven days. Items that belong to this week,"),
        ("", "on no particular day, not urgent. One item per line, each line ending with \";\"."),
        ("", "Something with a fixed day goes in C. Something without a day goes in D."),
        ("", "Something to do on a future day goes straight into that day's C."),
        ("", "Column D is a merged block: read and write the top cell of the block only."),
        ("", ""),
        ("3. The three markers", ""),
        ("", "no marker  =  planned, not started. The default state of anything new."),
        ("", "[~]        =  opened, not finished. Only on a day that really was worked."),
        ("", "[x]        =  finished."),
        ("", "[-]        =  dropped. Only when the user says it is off."),
        ("", "A marker records what happened on that day. Anything just scheduled carries no marker,"),
        ("", "including items carried over from somewhere else."),
        ("", ""),
        ("4. How an item is worded", ""),
        ("", "Short. Name the thing, not the method. \"Fix the Q3 report\" beats a sentence."),
        ("", "Meetings start with MTG- : \"MTG-9:30 vendor call\". No invented times."),
        ("", "Marker first, then the words. No bold, no colour, no numbering."),
        ("", ""),
        ("5. The Tracker", ""),
        ("", "Only items the user asked to track. One row per item, 11 columns."),
        ("", "ID: highest number plus one. Item: a name you can recognise later."),
        ("", "Counterpart: who you deal with, who owes you a reply. Blank if none."),
        ("", "Due: a real date, or TBD. Never an estimate standing in for a date."),
        ("", "Status: Not started / In progress / Done / Dropped. Nothing else."),
        ("", "Priority: Low / Medium / High. Default Medium."),
        ("", "Progress: append \"03-09 what happened\" each time, separated by \";\". Never rewrite old entries."),
        ("", "Next action: the next concrete move, specific enough to just do. The Schedule is built from these."),
        ("", "Updated: the date of this edit, full form 2026-12-14."),
        ("", "Notes: temporary. Context: background, blockers, promises made."),
        ("", ""),
        ("6. Moving is not deferring", ""),
        ("", "Move = do it another day. Delete the source entry, write it at the target. Nothing left behind."),
        ("", "Defer = started, not finished. Keep the source entry and mark it [~]. Write a fresh unmarked"),
        ("", "entry at the target. Both stay, so a vertical look shows the item slipping."),
        ("", "\"Push it to tomorrow\" is a move. \"Didn't finish, continuing tomorrow\" is a defer."),
        ("", ""),
        ("7. Before you trust an edit", ""),
        ("", "Re-read the cell immediately before writing. Someone may have edited it on a phone."),
        ("", "Change one entry, leave the rest character for character. Write the whole cell back."),
        ("", "Read it back and compare: the change landed, nothing else moved, no item lost."),
        ("", ""),
        ("8. Before uploading to the cloud", ""),
        ("", "Delete the EXAMPLE rows on the Tracker, and this sheet if you like a lean file."),
        ("", "Keep the header row and the Setup sheet: both are read by the skill."),
        ("", "Rename the file to whatever you want; tell the skill the new name or path."),
    ]

    r = 2
    for head, body in blocks:
        if head:
            ws.cell(row=r, column=2, value=head).font = SUB_FONT
            ws.row_dimensions[r].height = 22
            r += 1
        if body:
            c = ws.cell(row=r, column=2, value=body)
            c.font = BODY_FONT
            c.alignment = Alignment(vertical="center")
            r += 1
    return ws


def main():
    ap = argparse.ArgumentParser(description="Build the Daily Secretary ledger workbook")
    ap.add_argument("--out", default="assets/daily-secretary-ledger.xlsx")
    ap.add_argument("--weeks", type=int, default=20, help="weeks to pre-build (default 20)")
    ap.add_argument("--start", default="", help="first Monday, YYYY-MM-DD (default: this week)")
    ap.add_argument("--with-samples", action="store_true",
                    help="add two EXAMPLE rows to the Tracker")
    args = ap.parse_args()

    if args.start:
        start = datetime.date.fromisoformat(args.start)
    else:
        today = datetime.date.today()
        start = today - datetime.timedelta(days=today.weekday())
    start = start - datetime.timedelta(days=start.weekday())

    wb = Workbook()
    wb.remove(wb.active)

    build_schedule(wb, start, args.weeks)
    build_tracker(wb, args.with_samples)
    build_setup(wb)
    build_howto(wb)

    out = args.out
    parent = os.path.dirname(out)
    if parent:
        os.makedirs(parent, exist_ok=True)
    wb.save(out)

    print("written: %s" % out)
    print("  Schedule: %d weeks from %s, column D merged per week" % (args.weeks, start.isoformat()))
    print("  Tracker: 11 columns, status and priority dropdowns")
    print("  Setup: %d settings" % len(SETTINGS))
    print("  How to use: structure, markers, rules")


if __name__ == "__main__":
    main()
