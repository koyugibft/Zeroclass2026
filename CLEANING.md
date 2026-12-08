# Netflix data cleaning

Run: `python clean_and_split.py CATALOG.csv EVENTS.csv` (needs pandas).

Earlier steps: `clean_data.py` (first, less strict cleaning) and `split_titles.py` (catalog split by release date at 2026-03-01, output in data/title_split_2026-03-01).

Duplicates and rows with missing values are removed (blank secondary_genre is allowed).
Events before 2026-11-10 are training; on or after are holdout.

clean_and_split.py also removes events with watch_seconds over 3600 and events whose title_id is not in the cleaned catalog.
