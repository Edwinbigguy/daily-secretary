#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Daily Secretary - safe read/write for the ledger workbook.

Every write follows the same contract: re-read the cell, change exactly one
entry, write the whole cell back, then read the file again and compare.
A mismatch is reported as an error, never silently accepted.

Commands
    show      what is on a given day, its week, what is overdue, what is tracked
    probe     test one write into a scratch column, read it back, clean up
    append    add an item to a day or to a week block
    mark      set one entry to [~] / [x] / [-] / no marker
    move      do it another day: source entry is deleted
    defer     started, not finished: source entry stays and is marked [~]
    track     list / add / update / close rows on the Tracker sheet
    check     structural check: dates, weekday column, merged blocks, IDs

Usage
    python scripts/ledger.py show --book ledger.xlsx --date 2026-12-14
    python scripts/ledger.py append --book ledger.xlsx --date today --text "Fix Q3 report"
    python scripts/ledger.py mark --book ledger.xlsx --date today --match "Q3" --state done
    python scripts/ledger.py move --book ledger.xlsx --from today --match "Q3" --to tomorrow
    python scripts/ledger.py defer --book ledger.xlsx --from today --match "Q3" --to tomorrow
    python scripts/ledger.py track add --book ledger.xlsx --item "Vendor API" --next "Send the test plan"
    python scripts/ledger.py track list --book ledger.xlsx

Requires openpyxl. Nothing else.
"""

import argparse
import datetime
import json
import os
import re
import sys

try:
    from openpyxl import load_workbook
except ImportError:
    print("openpyxl is required: pip install openpyxl", file=sys.stderr)
    sys.exit(1)

SCHEDULE = "Schedule"
TRACKER = "Tracker"
SETUP = "Setup"

MARKER_BY_STATE = {"partial": "[~]", "done": "[x]", "void": "[-]", "planned": ""}
MARKER_RE = re.compile(r"^\s*(\[~\]|\[x\]|\[-\])\s*")
DEFAULT_SETUP = {
    "capacity_hours_per_day": "6",
    "workday_end": "18:00",
    "workdays": "Mon,Tue,Wed,Thu,Fri",
    "item_separator": ";",
    "meeting_prefix": "MTG-",
    "marker_partial": "[~]",
    "marker_done": "[x]",
    "marker_void": "[-]",
    "default_meeting_hours": "1",
    "default_priority": "Medium",
    "tracker_statuses": "Not started;In progress;Done;Dropped",
    "tracker_priorities": "Low;Medium;High",
    "date_format": "YYYY-MM-DD",
}


class LedgerError(Exception):
    pass


# ---------------------------------------------------------------- basics

def parse_date(text):
    text = (text or "").strip().lower()
    today = datetime.date.today()
    if text in ("today", "now", ""):
        return today
    if text == "tomorrow":
        return today + datetime.timedelta(days=1)
    if text == "yesterday":
        return today - datetime.timedelta(days=1)
    m = re.fullmatch(r"(\d{4})-(\d{1,2})-(\d{1,2})", text)
    if m:
        return datetime.date(int(m.group(1)), int(m.group(2)), int(m.group(3)))
    m = re.fullmatch(r"(\d{1,2})[-/](\d{1,2})", text)
    if m:
        return datetime.date(today.year, int(m.group(1)), int(m.group(2)))
    raise LedgerError("cannot read date %r (use YYYY-MM-DD, today, tomorrow)" % text)


def split_marker(entry):
    """('', 'Fix report') or ('[x]', 'Fix report')."""
    m = MARKER_RE.match(entry)
    if not m:
        return "", entry.strip()
    return m.group(1), entry[m.end():].strip()


def norm(text):
    return re.sub(r"\s+", " ", text.strip()).casefold()


def read_setup(wb):
    setup = dict(DEFAULT_SETUP)
    if SETUP not in wb.sheetnames:
        return setup
    ws = wb[SETUP]
    for row in ws.iter_rows(min_row=2, max_col=2, values_only=True):
        if row and row[0]:
            key = str(row[0]).strip()
            val = "" if row[1] is None else str(row[1]).strip()
            if key and val:
                setup[key] = val
    return setup


def find_row(ws, date_str):
    for r in range(2, ws.max_row + 1):
        v = ws.cell(row=r, column=1).value
        if v is None:
            continue
        if isinstance(v, (datetime.date, datetime.datetime)):
            if v.strftime("%Y-%m-%d") == date_str:
                return r
        elif str(v).strip() == date_str:
            return r
    return None


def week_block(ws, row, date_by_row):
    """(top_row, bottom_row, coord) of the merged week block holding this row."""
    for rng in ws.merged_cells.ranges:
        if rng.min_col <= 4 <= rng.max_col and rng.min_row <= row <= rng.max_row:
            return rng.min_row, rng.max_row, "D%d" % rng.min_row
    # fallback: consecutive rows in the same ISO week
    d = date_by_row.get(row)
    if d is None:
        return row, row, "D%d" % row
    iso = d.isocalendar()[:2]
    top = row
    while top - 1 in date_by_row and date_by_row[top - 1].isocalendar()[:2] == iso:
        top -= 1
    bottom = row
    while bottom + 1 in date_by_row and date_by_row[bottom + 1].isocalendar()[:2] == iso:
        bottom += 1
    return top, bottom, "D%d" % top


def dates_by_row(ws):
    out = {}
    for r in range(2, ws.max_row + 1):
        v = ws.cell(row=r, column=1).value
        if v is None:
            continue
        try:
            if isinstance(v, (datetime.date, datetime.datetime)):
                out[r] = datetime.date(v.year, v.month, v.day)
            else:
                out[r] = datetime.date.fromisoformat(str(v).strip())
        except ValueError:
            continue
    return out


def get_text(ws, coord):
    v = ws[coord].value
    return "" if v is None else str(v)


def parse_entries(text, sep, week):
    if week:
        lines = [ln for ln in text.splitlines() if ln.strip()]
        return lines
    return [c for c in text.split(sep) if c.strip()]


def render_entries(entries, sep, week):
    if week:
        out = []
        for e in entries:
            e = e.rstrip()
            out.append(e if e.endswith(sep) else e + sep)
        return "\n".join(out)
    return sep.join(e.strip() for e in entries)


def entry_body(entry, sep):
    raw = entry.rstrip()
    if sep and raw.endswith(sep):
        raw = raw[: -len(sep)]
    return split_marker(raw)[1]


def match_entry(entries, query, sep):
    q = norm(query)
    exact, loose = [], []
    for i, e in enumerate(entries):
        body = norm(entry_body(e, sep))
        if body == q:
            exact.append(i)
        elif q and q in body:
            loose.append(i)
    hits = exact or loose
    if not hits:
        raise LedgerError("no entry matches %r" % query)
    if len(hits) > 1:
        listing = "\n".join("  - %s" % entry_body(entries[i], sep) for i in hits)
        raise LedgerError("ambiguous match for %r, say which one:\n%s" % (query, listing))
    return hits[0]


# ---------------------------------------------------------------- writes

def commit(wb, path, expectations):
    """Save to a temp file, re-read it, compare every expected cell, then swap in."""
    tmp = path + ".tmp.xlsx"
    wb.save(tmp)
    try:
        check = load_workbook(tmp)
        for sheet, coord, expected in expectations:
            got = get_text(check[sheet], coord)
            if got != expected:
                raise LedgerError(
                    "read-back mismatch at %s!%s\n  expected: %r\n  found:    %r\n"
                    "nothing was written" % (sheet, coord, expected, got))
        check.close()
        os.replace(tmp, path)
    finally:
        if os.path.exists(tmp):
            try:
                os.remove(tmp)
            except OSError:
                pass


def cell_ctx(wb, date):
    """Everything needed to write on a date: sheet, row, day coord, week coord."""
    ws = wb[SCHEDULE]
    row = find_row(ws, date.isoformat())
    if row is None:
        known = sorted(dates_by_row(ws).values())
        span = ("%s .. %s" % (known[0].isoformat(), known[-1].isoformat())) if known else "nothing"
        raise LedgerError(
            "%s is not in the Schedule sheet (covers %s). Add the row by hand or "
            "re-run make_ledger.py with a later --start." % (date.isoformat(), span))
    top, bottom, wcoord = week_block(ws, row, dates_by_row(ws))
    return ws, row, "C%d" % row, wcoord, top, bottom


def append_to(ws, coord, text, sep, week):
    current = get_text(ws, coord)
    entries = parse_entries(current, sep, week)
    if any(norm(entry_body(e, sep)) == norm(text) for e in entries):
        raise LedgerError("%r is already in %s" % (text, coord))
    entries.append(text.strip())
    return render_entries(entries, sep, week)


# ---------------------------------------------------------------- commands

def cmd_show(args, wb, setup):
    sep = setup["item_separator"]
    date = parse_date(args.date)
    ws, row, ccoord, wcoord, top, bottom = cell_ctx(wb, date)
    day_entries = parse_entries(get_text(ws, ccoord), sep, False)
    week_entries = parse_entries(get_text(ws, wcoord), sep, True)
    dmap = dates_by_row(ws)

    carry = []
    for r in sorted(dmap):
        d = dmap[r]
        if d >= date or (date - d).days > args.days_back:
            continue
        for e in parse_entries(get_text(ws, "C%d" % r), sep, False):
            mk, body = split_marker(e)
            if mk in (setup["marker_done"], setup["marker_void"]):
                continue
            carry.append((d.isoformat(), mk or "-", body))

    tracker = []
    if TRACKER in wb.sheetnames:
        tws = wb[TRACKER]
        for r in range(2, tws.max_row + 1):
            item = tws.cell(row=r, column=2).value
            if not item:
                continue
            status = str(tws.cell(row=r, column=5).value or "").strip()
            if status.lower() in ("done", "dropped"):
                continue
            tracker.append({
                "id": tws.cell(row=r, column=1).value,
                "item": str(item),
                "due": str(tws.cell(row=r, column=4).value or ""),
                "status": status,
                "priority": str(tws.cell(row=r, column=6).value or ""),
                "next": str(tws.cell(row=r, column=8).value or ""),
            })

    data = {
        "date": date.isoformat(),
        "weekday": date.strftime("%a"),
        "addresses": {"day": "%s!%s" % (SCHEDULE, ccoord),
                      "week": "%s!%s" % (SCHEDULE, wcoord),
                      "week_rows": [top, bottom]},
        "day_plan": [{"marker": split_marker(e)[0], "item": split_marker(e)[1]}
                     for e in day_entries],
        "week_plan": [{"marker": split_marker(e)[0], "item": split_marker(e)[1]}
                      for e in week_entries],
        "carry_over": [{"date": d, "marker": m, "item": b} for d, m, b in carry],
        "tracker_open": tracker,
        "capacity": {"hours": setup["capacity_hours_per_day"],
                     "workday_end": setup["workday_end"],
                     "workdays": setup["workdays"]},
    }

    if args.json:
        print(json.dumps(data, indent=2, ensure_ascii=False))
        return

    print("DATE   %s (%s)" % (data["date"], data["weekday"]))
    print("CELLS  day=%s  week=%s (rows %d-%d)"
          % (data["addresses"]["day"], data["addresses"]["week"], top, bottom))
    print("\nDAY PLAN (%d)" % len(day_entries))
    for e in day_entries:
        print("  %s" % e)
    if not day_entries:
        print("  (empty)")
    print("\nWEEK PLAN (%d)" % len(week_entries))
    for e in week_entries:
        print("  %s" % e)
    if not week_entries:
        print("  (empty)")
    print("\nCARRY-OVER, last %d days (%d)" % (args.days_back, len(carry)))
    for d, m, b in carry:
        print("  %s  %s %s" % (d, m, b))
    if not carry:
        print("  (nothing unfinished)")
    print("\nTRACKER OPEN (%d)" % len(tracker))
    for t in tracker:
        print("  #%s  %s  [%s | %s | due %s]  next: %s"
              % (t["id"], t["item"], t["status"], t["priority"], t["due"] or "TBD", t["next"]))
    if not tracker:
        print("  (nothing tracked)")
    print("\nCAPACITY  %s h/day, ends %s, workdays %s"
          % (data["capacity"]["hours"], data["capacity"]["workday_end"],
             data["capacity"]["workdays"]))


def cmd_probe(args, wb, setup):
    date = parse_date(args.date)
    ws, row, _, _, _, _ = cell_ctx(wb, date)
    col = 5
    while ws.cell(row=row, column=col).value not in (None, ""):
        col += 1
    coord = "%s%d" % (chr(64 + col) if col <= 26 else "A", row)
    if col > 26:
        raise LedgerError("scratch column is beyond Z, clean up the sheet first")
    token = "probe-%s" % datetime.datetime.now().strftime("%H%M%S")
    ws[coord] = token
    commit(wb, args.book, [(SCHEDULE, coord, token)])
    ws[coord] = None
    commit(wb, args.book, [(SCHEDULE, coord, "")])
    print("probe ok: wrote and cleared %s!%s (row %d resolves to %s)"
          % (SCHEDULE, coord, row, date.isoformat()))


def cmd_append(args, wb, setup):
    sep = setup["item_separator"]
    date = parse_date(args.date)
    ws, row, ccoord, wcoord, _, _ = cell_ctx(wb, date)
    week = args.target == "week"
    coord = wcoord if week else ccoord
    new = append_to(ws, coord, args.text, sep, week)
    ws[coord] = new
    commit(wb, args.book, [(SCHEDULE, coord, new)])
    print("added to %s!%s (%s, %s): %s"
          % (SCHEDULE, coord, date.isoformat(), "week" if week else "day", args.text))


def _mark(ws, coord, index, state, sep, week, entries):
    body = entry_body(entries[index], sep)
    marker = MARKER_BY_STATE[state]
    entries[index] = ("%s %s" % (marker, body)).strip() if marker else body
    return render_entries(entries, sep, week), entries[index].rstrip(sep).strip()


def cmd_mark(args, wb, setup):
    sep = setup["item_separator"]
    date = parse_date(args.date)
    ws, row, ccoord, wcoord, _, _ = cell_ctx(wb, date)
    week = args.target == "week"
    coord = wcoord if week else ccoord
    entries = parse_entries(get_text(ws, coord), sep, week)
    idx = match_entry(entries, args.match, sep)
    new, marked = _mark(ws, coord, idx, args.state, sep, week, entries)
    ws[coord] = new
    commit(wb, args.book, [(SCHEDULE, coord, new)])
    print("%s!%s -> %s: %s" % (SCHEDULE, coord, args.state, marked))


def _move_or_defer(args, wb, setup, keep_source):
    sep = setup["item_separator"]
    src = parse_date(args.from_date)
    dst = parse_date(args.to_date)

    sws, srow, sc, swc, _, _ = cell_ctx(wb, src)
    s_week = args.from_target == "week"
    s_coord = swc if s_week else sc
    entries = parse_entries(get_text(sws, s_coord), sep, s_week)
    idx = match_entry(entries, args.match, sep)
    body = entry_body(entries[idx], sep)

    if keep_source:
        entries[idx] = "%s %s" % (setup["marker_partial"], body)
        s_new = render_entries(entries, sep, s_week)
    else:
        entries.pop(idx)
        s_new = render_entries(entries, sep, s_week)

    tws, trow, tc, twc, _, _ = cell_ctx(wb, dst)
    t_week = args.to_target == "week"
    t_coord = twc if t_week else tc
    if tws is sws and t_coord == s_coord:
        raise LedgerError("source and target are the same cell")
    t_new = append_to(tws, t_coord, body, sep, t_week)

    sws[s_coord] = s_new
    tws[t_coord] = t_new
    commit(wb, args.book, [(SCHEDULE, s_coord, s_new), (SCHEDULE, t_coord, t_new)])
    verb = "deferred" if keep_source else "moved"
    print("%s %r: %s -> %s" % (verb, body, s_coord, t_coord))
    if keep_source:
        print("  source kept and marked %s, target written without a marker"
              % setup["marker_partial"])
    else:
        print("  source entry deleted, target written without a marker")


def cmd_move(args, wb, setup):
    _move_or_defer(args, wb, setup, keep_source=False)


def cmd_defer(args, wb, setup):
    _move_or_defer(args, wb, setup, keep_source=True)


def _tracker(wb):
    if TRACKER not in wb.sheetnames:
        raise LedgerError("workbook has no %s sheet" % TRACKER)
    return wb[TRACKER]


def _tracker_rows(ws):
    rows = []
    for r in range(2, ws.max_row + 1):
        if ws.cell(row=r, column=2).value:
            rows.append(r)
    return rows


def cmd_track(args, wb, setup):
    ws = _tracker(wb)
    if args.action == "list":
        rows = _tracker_rows(ws)
        if not rows:
            print("tracker is empty")
            return
        for r in rows:
            vals = [ws.cell(row=r, column=c).value for c in range(1, 12)]
            print("#%s  %s  [%s | %s | due %s]\n    next: %s\n    updated: %s"
                  % (vals[0], vals[1], vals[4] or "", vals[5] or "", vals[3] or "TBD",
                     vals[7] or "-", vals[8] or "-"))
        return

    if args.action == "add":
        rows = _tracker_rows(ws)
        next_id = 1
        for r in rows:
            try:
                next_id = max(next_id, int(ws.cell(row=r, column=1).value or 0) + 1)
            except (TypeError, ValueError):
                pass
        r = (rows[-1] + 1) if rows else 2
        values = {
            1: next_id, 2: args.item, 3: args.counterpart or "", 4: args.due or "TBD",
            5: args.status or "Not started", 6: args.priority or setup["default_priority"],
            7: args.progress or "", 8: args.next, 9: datetime.date.today().isoformat(),
            10: args.notes or "", 11: args.context or "",
        }
        for c, v in values.items():
            ws.cell(row=r, column=c, value=v)
        exp = [(TRACKER, "%s%d" % (chr(64 + c), r), str(v)) for c, v in values.items()]
        commit(wb, args.book, exp)
        print("tracker row %d added: #%s %s" % (r, next_id, args.item))
        return

    target = None
    if args.id:
        for r in _tracker_rows(ws):
            if str(ws.cell(row=r, column=1).value).strip() == str(args.id).strip():
                target = r
                break
    elif args.match:
        for r in _tracker_rows(ws):
            if norm(args.match) in norm(str(ws.cell(row=r, column=2).value)):
                if target:
                    raise LedgerError("more than one tracker row matches %r" % args.match)
                target = r
    if target is None:
        raise LedgerError("no tracker row found, pass --id")

    updates = {}
    if args.action == "close":
        updates[5] = "Done"
        updates[8] = ""
    else:
        if args.status:
            updates[5] = args.status
        if args.next is not None:
            updates[8] = args.next
        if args.progress:
            old = str(ws.cell(row=target, column=7).value or "").strip()
            stamp = args.stamp or datetime.date.today().strftime("%m-%d")
            piece = "%s %s" % (stamp, args.progress.strip())
            updates[7] = ("%s; %s" % (old, piece)).strip("; ") if old else piece
        if args.due:
            updates[4] = args.due
        if args.priority:
            updates[6] = args.priority
        if args.notes:
            updates[10] = args.notes
        if args.context:
            updates[11] = args.context
    if not updates:
        raise LedgerError("nothing to change, pass at least one field")
    updates[9] = datetime.date.today().isoformat()

    for c, v in updates.items():
        ws.cell(row=target, column=c, value=v)
    exp = [(TRACKER, "%s%d" % (chr(64 + c), target), str(v)) for c, v in updates.items()]
    commit(wb, args.book, exp)
    print("tracker row %d updated: %s"
          % (target, ", ".join("%s=%r" % (chr(64 + c), v) for c, v in sorted(updates.items()))))


def cmd_check(args, wb, setup):
    problems = []
    ws = wb[SCHEDULE]
    dmap = dates_by_row(ws)
    for r, d in dmap.items():
        day = str(ws.cell(row=r, column=2).value or "").strip()
        if day and day != d.strftime("%a"):
            problems.append("row %d: date %s but Day column says %r" % (r, d, day))
    merged = set()
    for rng in ws.merged_cells.ranges:
        if rng.min_col == 4 and rng.max_col == 4:
            merged.add((rng.min_row, rng.max_row))
    for top, bottom in merged:
        if (bottom - top + 1) != 7:
            problems.append("week block D%d:D%d spans %d rows, expected 7"
                            % (top, bottom, bottom - top + 1))
    covered = {r for t, b in merged for r in range(t, b + 1)}
    missing = [r for r in dmap if r not in covered]
    if missing:
        problems.append("rows not inside a week block: %s" % missing[:10])
    if TRACKER in wb.sheetnames:
        ids = [wb[TRACKER].cell(row=r, column=1).value for r in _tracker_rows(wb[TRACKER])]
        dupes = {i for i in ids if ids.count(i) > 1}
        if dupes:
            problems.append("duplicate tracker IDs: %s" % sorted(dupes, key=str))
        allowed = [s.strip() for s in setup["tracker_statuses"].split(";")]
        for r in _tracker_rows(wb[TRACKER]):
            st = str(wb[TRACKER].cell(row=r, column=5).value or "").strip()
            if st and st not in allowed:
                problems.append("tracker row %d: status %r not in %s" % (r, st, allowed))
    if problems:
        print("FAIL")
        for p in problems:
            print("  - %s" % p)
        sys.exit(1)
    print("OK  %d days, %d week blocks, no structural problems"
          % (len(dmap), len(merged)))


# ---------------------------------------------------------------- cli

def main():
    ap = argparse.ArgumentParser(description="Daily Secretary ledger tool")
    ap.add_argument("--book", default="ledger.xlsx", help="path to the workbook")
    sub = ap.add_subparsers(dest="cmd", required=True)

    p = sub.add_parser("show", help="read a day, its week, carry-over, tracker")
    p.add_argument("--date", default="today")
    p.add_argument("--days-back", type=int, default=14)
    p.add_argument("--json", action="store_true")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("probe", help="test one write, then clean it up")
    p.add_argument("--date", default="today")
    p.set_defaults(func=cmd_probe)

    p = sub.add_parser("append", help="add an item")
    p.add_argument("--date", default="today")
    p.add_argument("--text", required=True)
    p.add_argument("--target", choices=["day", "week"], default="day")
    p.set_defaults(func=cmd_append)

    p = sub.add_parser("mark", help="set one entry's marker")
    p.add_argument("--date", default="today")
    p.add_argument("--match", required=True)
    p.add_argument("--state", choices=list(MARKER_BY_STATE), required=True)
    p.add_argument("--target", choices=["day", "week"], default="day")
    p.set_defaults(func=cmd_mark)

    for name, func, helptext in (
        ("move", cmd_move, "do it another day, source deleted"),
        ("defer", cmd_defer, "started not finished, source kept and marked"),
    ):
        p = sub.add_parser(name, help=helptext)
        p.add_argument("--from", dest="from_date", default="today")
        p.add_argument("--match", required=True)
        p.add_argument("--to", dest="to_date", required=True)
        p.add_argument("--from-target", choices=["day", "week"], default="day")
        p.add_argument("--to-target", choices=["day", "week"], default="day")
        p.set_defaults(func=func)

    p = sub.add_parser("track", help="tracker sheet")
    p.add_argument("action", choices=["list", "add", "update", "close"])
    p.add_argument("--id")
    p.add_argument("--match")
    p.add_argument("--item")
    p.add_argument("--next", dest="next")
    p.add_argument("--progress")
    p.add_argument("--stamp", help="date stamp for a progress entry, MM-DD")
    p.add_argument("--due")
    p.add_argument("--status")
    p.add_argument("--priority")
    p.add_argument("--counterpart")
    p.add_argument("--notes")
    p.add_argument("--context")
    p.set_defaults(func=cmd_track)

    p = sub.add_parser("check", help="structural check")
    p.set_defaults(func=cmd_check)

    args = ap.parse_args()
    if not os.path.exists(args.book):
        raise SystemExit("no workbook at %s" % args.book)

    wb = load_workbook(args.book)
    setup = read_setup(wb)
    try:
        if args.cmd == "track" and args.action == "add" and not args.next:
            raise LedgerError("--next is required: the next concrete action")
        if args.cmd == "track" and args.action == "add" and not args.item:
            raise LedgerError("--item is required")
        args.func(args, wb, setup)
    except LedgerError as exc:
        print("ERROR: %s" % exc, file=sys.stderr)
        sys.exit(2)


if __name__ == "__main__":
    main()
