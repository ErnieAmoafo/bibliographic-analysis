import json
import re
from pathlib import Path
import pandas as pd

INPUT_PATH = Path("data/processed/ghana_books_all.jsonl")
CLEAN_JSONL = Path("data/processed/ghana_books_clean.jsonl")
CLEAN_CSV = Path("data/processed/ghana_books_clean.csv")

# Canonical city mapping for common Ghanaian ISBD variations
CITY_PATTERNS: list[tuple[re.Pattern, str]] = [
    (re.compile(r"\blegon\b", re.IGNORECASE), "Legon"),
    (re.compile(r"\baccra\b", re.IGNORECASE), "Accra"),
    (re.compile(r"\bkumasi\b", re.IGNORECASE), "Kumasi"),
    (re.compile(r"\btema\b", re.IGNORECASE), "Tema"),
    (re.compile(r"\bcape\s*coast\b", re.IGNORECASE), "Cape Coast"),
    (re.compile(r"\btamale\b", re.IGNORECASE), "Tamale"),
    (re.compile(r"\bsekondi|takoradi\b", re.IGNORECASE), "Sekondi-Takoradi"),
    (re.compile(r"\bkoforidua\b", re.IGNORECASE), "Koforidua"),
    (re.compile(r"\bho\b", re.IGNORECASE), "Ho"),
    (re.compile(r"\bwinneba\b", re.IGNORECASE), "Winneba"),
    (re.compile(r"\bsunyani\b", re.IGNORECASE), "Sunyani"),
    (re.compile(r"\bbolgatanga\b", re.IGNORECASE), "Bolgatanga"),
    (re.compile(r"\bwa\b", re.IGNORECASE), "Wa"),
]


def normalize_place(raw_place: str | None) -> str | None:
    """Strip ISBD punctuation and map Ghanaian city variants to canonical names."""
    if not raw_place:
        return None
    cleaned = re.sub(r"[\[\]?.,:;]+", "", raw_place).strip()
    if not cleaned:
        return None
    if re.fullmatch(r"s\s*l", cleaned, re.IGNORECASE):
        return "Unknown (s.l.)"
    for pattern, canonical in CITY_PATTERNS:
        if pattern.search(cleaned):
            return canonical
    if cleaned.lower() == "ghana":
        return "Ghana (Unspecified City)"
    # Strip trailing 'Ghana' from smaller towns (e.g., 'Aboso Ghana' -> 'Aboso')
    cleaned = re.sub(r"\s+ghana$", "", cleaned, flags=re.IGNORECASE).strip()
    return cleaned


def normalize_publisher(raw_pub: str | None) -> str | None:
    """Strip trailing ISBD punctuation and standardize 's.n.' (unknown publisher)."""
    if not raw_pub:
        return None
    cleaned = raw_pub.strip(" :;,./[]")
    if not cleaned:
        return None
    if re.fullmatch(r"s\.?\s*n\.?", cleaned, re.IGNORECASE):
        return "Unknown (s.n.)"
    return cleaned


def parse_year_008(raw_008: str | None) -> tuple[int | None, str]:
    """Extract clean 4-digit year and date certainty status from MARC Field 008."""
    if not raw_008 or len(raw_008) < 11:
        return None, "missing"
    year_str = raw_008[7:11].strip()
    if year_str.isdigit():
        year = int(year_str)
        if 1800 <= year <= 2016:
            return year, "exact"
        return None, "out_of_range"
    return None, "uncertain"


def clean_dataset(input_path: Path = INPUT_PATH) -> pd.DataFrame:
    cleaned_records = []
    with open(input_path, encoding="utf-8") as fh:
        for line in fh:
            rec = json.loads(line)
            year_clean, year_status = parse_year_008(rec.get("raw_008"))
            rec["pub_place_clean"] = normalize_place(rec.get("pub_place"))
            rec["publisher_clean"] = normalize_publisher(rec.get("publisher"))
            rec["pub_year_clean"] = year_clean
            rec["pub_year_status"] = year_status
            rec["subject_count"] = len(rec.get("subjects") or [])
            cleaned_records.append(rec)

    with open(CLEAN_JSONL, "w", encoding="utf-8") as out:
        for rec in cleaned_records:
            out.write(json.dumps(rec, ensure_ascii=False) + "\n")

    df = pd.DataFrame(cleaned_records)
    df.to_csv(CLEAN_CSV, index=False)
    return df


if __name__ == "__main__":
    df = clean_dataset()
    print(f"Cleaned {len(df):,} records -> {CLEAN_JSONL} & {CLEAN_CSV}")
    print("\n--- Top 10 Normalized Publication Places ---")
    print(df["pub_place_clean"].value_counts().head(10).to_string())
    print("\n--- Date Certainty Breakdown ---")
    print(df["pub_year_status"].value_counts().to_string())