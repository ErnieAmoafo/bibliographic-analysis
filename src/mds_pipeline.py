import gzip
import json
from pathlib import Path
import requests
from pymarc import MARCReader
from tqdm import tqdm

BASE_URL = "https://www.loc.gov/cds/downloads/MDSConnect"
RAW_DIR = Path("data/raw")
OUTPUT_FILE = Path("data/processed/ghana_books_all.jsonl")

# Add or remove MDSConnect release years here if you want to change the scope of the pipeline run (2014, 2016).
TARGET_YEARS = [2016]

RAW_DIR.mkdir(parents=True, exist_ok=True)
OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)


def download_part(filename: str) -> Path | None:
    """Download a single .gz segment atomically. Returns None if HTTP 404 (end of year)."""
    dest = RAW_DIR / filename
    if dest.exists() and dest.stat().st_size > 0:
        return dest

    url = f"{BASE_URL}/{filename}"
    tmp_path = dest.with_suffix(dest.suffix + ".tmp")

    with requests.get(url, stream=True, timeout=60) as r:
        if r.status_code == 404:
            return None
        r.raise_for_status()

        total_bytes = int(r.headers.get("content-length", 0))
        with (
            open(tmp_path, "wb") as f,
            tqdm(total=total_bytes, unit="B", unit_scale=True, desc=f"Downloading {filename}", leave=False) as bar,
        ):
            for chunk in r.iter_content(chunk_size=1024 * 1024):
                f.write(chunk)
                bar.update(len(chunk))

    tmp_path.rename(dest)
    return dest


def stream_filter_part(gz_path: Path, out_fh, year: int, part: int) -> tuple[int, int]:
    """Stream-parse a .gz MARC file and write Ghanaian records (Field 008 == 'gh') to JSONL."""
    scanned = 0
    matched = 0

    with (
        gzip.open(gz_path, "rb") as fh,
        tqdm(desc=f"Scanning {gz_path.name}", unit=" rec", leave=False) as bar,
    ):
        reader = MARCReader(fh, to_unicode=True, force_utf8=True, utf8_handling="replace")
        try:
            for record in reader:
                scanned += 1
                bar.update(1)

                if record is None:
                    continue

                f008 = record.get_fields("008")
                if not f008 or len(f008[0].data) < 18:
                    continue

                if f008[0].data[15:18].strip().lower() == "gh":
                    matched += 1
                    pub_field = record.get_fields("260", "264")
                    pub_place = (
                        pub_field[0]["a"].strip(" :;,[]")
                        if pub_field and "a" in pub_field[0]
                        else None
                    )

                    entry = {
                        "source_year": year,
                        "source_part": part,
                        "lccn": record["010"]["a"].strip() if "010" in record and "a" in record["010"] else None,
                        "title": record.title,
                        "author": record.author,
                        "pub_place": pub_place,
                        "publisher": record.publisher,
                        "pub_year_raw": record.pubyear,
                        "pub_year": f008[0].data[7:11].strip(),
                        "language": f008[0].data[35:38].strip() if len(f008[0].data) >= 38 else None,
                        "subjects": [s.value() for s in record.subjects],
                        "raw_008": f008[0].data,
                    }
                    out_fh.write(json.dumps(entry, ensure_ascii=False) + "\n")
        except EOFError:
            print(f"  [!] Warning: Unexpected EOF in {gz_path.name} after {scanned:,} records.")

    return scanned, matched


def run_pipeline(years: list[int], max_parts: int | None = None, keep_raw: bool = False):
    grand_total_scanned = 0
    grand_total_matched = 0

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out_fh:
        for year in years:
            print(f"\n=== Processing MDSConnect {year} ===")
            part = 1
            while True:
                if max_parts and part > max_parts:
                    break

                filename = f"BooksAll.{year}.part{part:02d}.utf8.gz"
                gz_path = download_part(filename)

                if gz_path is None:
                    print(f"Finished {year} (reached end at part {part - 1:02d}).")
                    break

                scanned, matched = stream_filter_part(gz_path, out_fh, year, part)
                grand_total_scanned += scanned
                grand_total_matched += matched
                print(f"  {filename}: scanned {scanned:,} | matched {matched:,}")

                if not keep_raw:
                    gz_path.unlink()

                part += 1

    print(f"\nDone. Total scanned: {grand_total_scanned:,} | Total Ghanaian records: {grand_total_matched:,}")


if __name__ == "__main__":
    # Dry-run on part01 of each year first; set max_parts=None for the full run to test the pipeline on all parts of each year. 
    # Set keep_raw=True to retain the downloaded .gz files.
    run_pipeline(TARGET_YEARS, max_parts=None, keep_raw=False)