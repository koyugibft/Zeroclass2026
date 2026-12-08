"""Usage: python split_titles.py "cleaned catalog.csv"
Titles released before the cutoff go to training; on or after it, to holdout."""
import sys
import pandas as pd

CUTOFF = "2026-03-01"

titles = pd.read_csv(sys.argv[1], dtype=str, keep_default_na=False)
early = pd.to_datetime(titles["release_date"], format="%Y-%m-%d") < CUTOFF
titles[early].to_csv("titles_training.csv", index=False)
titles[~early].to_csv("titles_holdout.csv", index=False)
print(f"training: {early.sum()}  holdout: {(~early).sum()}")
