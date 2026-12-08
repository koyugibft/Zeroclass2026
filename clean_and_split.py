#!/usr/bin/env python3
"""Remove duplicates and rows with missing data, then split events by date.

Usage: python clean_and_split.py CATALOG.csv EVENTS.csv [-o OUTPUT_FOLDER]
Requires pandas. A blank secondary_genre is allowed (no second genre).
"""
import argparse
from pathlib import Path

import pandas as pd

CUTOFF = "2026-11-10"  # events on or after this date go to the holdout file
OPTIONAL = {"secondary_genre"}


def clean(path, id_col, date_col):
    raw = pd.read_csv(path, dtype=str, keep_default_na=False)
    df = raw.apply(lambda c: c.str.strip())
    df = df.drop_duplicates().drop_duplicates(subset=id_col)
    duplicates = len(raw) - len(df)
    required = [c for c in df.columns if c not in OPTIONAL]
    complete = df[required].ne("").all(axis=1)
    dates = pd.to_datetime(df[date_col], format="%Y-%m-%d", errors="coerce")
    result = df[complete & dates.notna()]
    print(f"{Path(path).name}: {len(raw)} read, {duplicates} duplicates, "
          f"{(~complete).sum()} with missing data, "
          f"{(complete & dates.isna()).sum()} bad dates, {len(result)} kept")
    return result


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("catalog")
    p.add_argument("events")
    p.add_argument("-o", "--out", default="data", type=Path)
    a = p.parse_args()
    a.out.mkdir(parents=True, exist_ok=True)

    titles = clean(a.catalog, "title_id", "release_date")
    events = clean(a.events, "event_id", "event_datetime")
    early = pd.to_datetime(events["event_datetime"]) < CUTOFF

    titles.to_csv(a.out / "title_catalog_cleaned.csv", index=False)
    events[early].to_csv(a.out / "events_training.csv", index=False)
    events[~early].to_csv(a.out / "events_holdout.csv", index=False)
    print(f"training: {early.sum()}  holdout: {(~early).sum()}")
    print("events with no title in cleaned catalog:",
          (~events["title_id"].isin(titles["title_id"])).sum())


if __name__ == "__main__":
    main()
