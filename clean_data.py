#!/usr/bin/env python3
"""Clean the title catalog and viewing events CSVs (standard library only).

Usage: python clean_data.py CATALOG.csv EVENTS.csv [-o OUTPUT_FOLDER]
Originals are never modified. Removed rows are saved with the reason.
"""
import argparse
import csv
from datetime import datetime
from pathlib import Path

DATE_FORMATS = ["%Y-%m-%d", "%Y/%m/%d", "%d %b %Y", "%d %B %Y",
                "%b %d, %Y", "%B %d, %Y", "%d-%b-%Y"]
TIME_FORMATS = ["%H:%M:%S", "%H:%M"]


def parse_date(text):
    """Return YYYY-MM-DD (plus time if present), or None if invalid or ambiguous."""
    text = text.strip().replace("T", " ", 1) if text[:4].isdigit() else text.strip()
    for fmt in DATE_FORMATS:
        for time_fmt in [""] + TIME_FORMATS:
            try:
                d = datetime.strptime(text, f"{fmt} {time_fmt}".strip())
            except ValueError:
                continue
            return d.strftime("%Y-%m-%d %H:%M:%S" if time_fmt else "%Y-%m-%d")
    # 25/10/2026 and 10/25/2026 are clear; 03/04/2026 is not, so it is rejected.
    found = set()
    for fmt in ["%d/%m/%Y", "%m/%d/%Y", "%d-%m-%Y", "%m-%d-%Y"]:
        try:
            found.add(datetime.strptime(text, fmt).strftime("%Y-%m-%d"))
        except ValueError:
            pass
    return found.pop() if len(found) == 1 else None


def clean(path, out_dir, id_col, date_col, required, number_col, max_value, number_required):
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.reader(f)
        header = [h.strip() for h in next(reader)]
        rows = list(reader)

    missing = set(required + [id_col, date_col, number_col]) - set(header)
    if missing:
        raise SystemExit(f"{path}: missing columns {sorted(missing)}")

    kept, removed, seen_rows, seen_ids = [], [], {}, set()
    dates_fixed = 0
    for line, values in enumerate(rows, start=2):
        values = [v.strip() for v in values]

        def reject(reason):
            removed.append([line, reason] + values)

        if len(values) != len(header):
            reject("wrong number of fields")
            continue
        row = dict(zip(header, values))

        blank = [c for c in required + [id_col, date_col] if not row[c]]
        if number_required and not row[number_col]:
            blank.append(number_col)
        if blank:
            reject("missing " + ", ".join(blank))
            continue

        date = parse_date(row[date_col])
        if date is None:
            reject(f"invalid or ambiguous {date_col}")
            continue

        if row[number_col]:
            try:
                number = float(row[number_col])
            except ValueError:
                number = -1
            if not 0 <= number <= max_value:
                reject(f"impossible {number_col}")
                continue

        changed = date != row[date_col]
        row[date_col] = date
        key = tuple(row.values())
        if key in seen_rows:
            reject("exact duplicate")
            continue
        if row[id_col] in seen_ids:
            reject(f"repeated {id_col} (first one kept)")
            continue
        seen_rows[key] = line
        seen_ids.add(row[id_col])
        dates_fixed += changed
        kept.append(row)

    def save(name, head, data):
        with open(out_dir / name, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(head)
            w.writerows(data)

    stem = Path(path).stem
    save(f"{stem} - cleaned.csv", header, [[r[c] for c in header] for r in kept])
    save(f"{stem} - removed.csv", ["source_line", "reason"] + header, removed)
    print(f"{stem}: {len(rows)} read, {len(kept)} kept, "
          f"{len(removed)} removed, {dates_fixed} dates reformatted")
    return kept


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog")
    p.add_argument("events")
    p.add_argument("-o", "--out", default="cleaned", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)

    titles = clean(a.catalog, a.out, "title_id", "release_date",
                   ["title_name", "title_type"], "runtime_minutes", 1000, False)
    events = clean(a.events, a.out, "event_id", "event_datetime",
                   ["member_id", "title_id"], "watch_seconds", 86400, True)

    # Reported only: dropping these could throw away real viewing activity.
    known = {t["title_id"] for t in titles}
    print("Check: events with a title_id not in the catalog:",
          sum(e["title_id"] not in known for e in events))
    print("Check: events with more than 6 hours watched:",
          sum(float(e["watch_seconds"]) > 21600 for e in events))


if __name__ == "__main__":
    main()
