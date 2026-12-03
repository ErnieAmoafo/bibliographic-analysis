import json
from collections import Counter
from pathlib import Path
import pandas as pd

"This script assesses the completeness and quality of the Ghanaian bibliographic records extracted from the MDSConnect MARC files. "
"It generates summary statistics on metadata completeness, temporal span, top languages, publication places, publishers, and subject headings."

DATA_PATH = Path("data/processed/ghana_books_all.jsonl")

records = [json.loads(line) for line in open(DATA_PATH, encoding="utf-8")]
df = pd.DataFrame(records)

print(f"Total records: {len(df):,}")
print(f"Unique LCCNs:  {df['lccn'].nunique(dropna=True):,}")

# 1. Metadata Completeness (% non-null / non-empty)
print("\n--- Metadata Completeness ---")
for col in ["lccn", "title", "author", "pub_place", "publisher", "pub_year", "language"]:
    pct = df[col].notna().mean() * 100
    print(f"  {col:12s}: {pct:5.1f}%")
has_subjects = df["subjects"].apply(lambda x: len(x) > 0).mean() * 100
print(f"  {'subjects':12s}: {has_subjects:5.1f}%")

# 2. Temporal Span (clean 4-digit years)
years = pd.to_numeric(df["pub_year"], errors="coerce").dropna().astype(int)
years = years[(years >= 1800) & (years <= 2016)]
print(f"\n--- Temporal Span ---")
print(f"  Valid years: {len(years):,} / {len(df):,}")
print(f"  Range:       {years.min()} – {years.max()} (Median: {int(years.median())})")
print(f"  Pre-1957 (Gold Coast era): {(years < 1957).sum():,}")

# 3. Top Languages
print("\n--- Top 10 Languages (Field 008[35:38]) ---")
print(df["language"].value_counts().head(10).to_string())

# 4. Top Publication Places
print("\n--- Top 10 Publication Places (260/264 $a) ---")
print(df["pub_place"].value_counts().head(10).to_string())

# 5. Top Publishers
print("\n--- Top 10 Publishers ---")
print(df["publisher"].value_counts().head(10).to_string())

# 6. Top Subject Headings
all_subjects = Counter(s for subs in df["subjects"] for s in subs)
print("\n--- Top 10 Subject Headings (650/651) ---")
for subj, count in all_subjects.most_common(10):
    print(f"  {count:4d} | {subj}")