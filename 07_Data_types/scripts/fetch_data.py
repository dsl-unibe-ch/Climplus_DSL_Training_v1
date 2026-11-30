"""Download the real datasets used in the notebooks into ``07_Data_types/data/``.

Run from the repository root:

    uv run python 07_Data_types/scripts/fetch_data.py            # download only what is missing
    uv run python 07_Data_types/scripts/fetch_data.py --force    # re-download everything

The files are small and committed to the repository, so participants normally do
not need to run this. It documents *where the data come from* and lets the
instructor refresh them (e.g. to include the latest year).
"""

import argparse
import urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"

SOURCES = {
    # MeteoSwiss Open Government Data, Swiss National Basic Climatological Network (NBCN),
    # station Bern / Zollikofen (BER), daily homogenised values since 1864. Licence: CC BY 4.0.
    "meteoswiss/ogd-nbcn_ber_d_historical.csv":
        "https://data.geo.admin.ch/ch.meteoschweiz.ogd-nbcn/ber/ogd-nbcn_ber_d_historical.csv",
    "meteoswiss/ogd-nbcn_meta_parameters.csv":
        "https://data.geo.admin.ch/ch.meteoschweiz.ogd-nbcn/ogd-nbcn_meta_parameters.csv",
    "meteoswiss/ogd-nbcn_meta_stations.csv":
        "https://data.geo.admin.ch/ch.meteoschweiz.ogd-nbcn/ogd-nbcn_meta_stations.csv",
}


def fetch(rel_path: str, url: str, force: bool = False) -> Path:
    """Download ``url`` to ``data/rel_path`` unless it already exists (simple file cache)."""
    target = DATA / rel_path
    if target.exists() and not force:
        print(f"cached   {rel_path} ({target.stat().st_size / 1e6:.2f} MB)")
        return target
    target.parent.mkdir(parents=True, exist_ok=True)
    tmp = target.with_suffix(target.suffix + ".part")
    print(f"download {url}")
    urllib.request.urlretrieve(url, tmp)
    tmp.replace(target)  # only a complete download becomes the cached file
    print(f"saved    {rel_path} ({target.stat().st_size / 1e6:.2f} MB)")
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--force", action="store_true", help="re-download even if the file exists")
    args = parser.parse_args()
    for rel, url in SOURCES.items():
        fetch(rel, url, force=args.force)
