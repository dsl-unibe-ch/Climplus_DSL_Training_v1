"""Download the Climate Policy Database (CPDB) and write a slim copy for the S1 side notebook.

    uv run python 07_Data_types/scripts/fetch_cpdb.py            # use cached raw file if present
    uv run python 07_Data_types/scripts/fetch_cpdb.py --force    # re-download

Source: NewClimate Institute, Wageningen University & Research, PBL - Climate Policy Database,
Zenodo (concept record; latest version resolved at run time), licence CC BY 4.0.
The raw CSV (~5 MB) is cached in 07_Data_types/data/cache/ (gitignored); the slim CSV with the columns used
in 07_Data_types/07b_policy_timeseries.ipynb is written to 07_Data_types/data/cpdb/ and committed.
"""

import argparse
import json
import urllib.request
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RECORD = "7774473"  # any CPDB version; the API resolves the latest one
CACHE = ROOT / "data" / "cache"
OUT = ROOT / "data" / "cpdb"
COLUMNS = [
    "policy_id", "country_iso", "country", "jurisdiction", "policy_name", "decision_date",
    "policy_status", "sector", "policy_instrument", "policy_objective",
]


def latest_record():
    url = f"https://zenodo.org/api/records/{RECORD}/versions/latest"
    with urllib.request.urlopen(url, timeout=120) as r:
        rec = json.load(r)
    f = next(f for f in rec["files"] if f["key"].endswith(".csv"))
    return rec, f["key"], f"https://zenodo.org/records/{rec['id']}/files/{f['key']}?download=1"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true")
    args = ap.parse_args()

    rec, key, url = latest_record()
    raw = CACHE / key
    if args.force or not raw.exists():
        CACHE.mkdir(parents=True, exist_ok=True)
        print("downloading", url, flush=True)
        urllib.request.urlretrieve(url, raw)

    df = pd.read_csv(raw, usecols=COLUMNS)[COLUMNS]
    df["decision_date"] = pd.to_numeric(df["decision_date"], errors="coerce").astype("Int64")
    OUT.mkdir(parents=True, exist_ok=True)
    slim = OUT / "cpdb_slim.csv"
    df.to_csv(slim, index=False)
    meta = {
        "title": rec["metadata"]["title"],
        "file": key,
        "doi": rec["metadata"].get("doi"),
        "publication_date": rec["metadata"]["publication_date"],
        "licence": rec["metadata"].get("license", {}).get("id"),
        "creators": [c["name"] for c in rec["metadata"]["creators"]],
        "columns": COLUMNS,
    }
    (OUT / "source.json").write_text(json.dumps(meta, indent=2), encoding="utf-8")
    print(f"wrote {slim} ({len(df)} rows, {slim.stat().st_size / 1e6:.1f} MB)", flush=True)


if __name__ == "__main__":
    main()
