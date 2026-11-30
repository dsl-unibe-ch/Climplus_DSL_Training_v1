"""Refresh the pre-downloaded copies in offline_data/ (run by the instructor before the course, needs internet).

    uv run python download_offline_data.py

The tools read these files instead of calling the APIs (see offline.py), so a full room does not
hit rate limits. Each file covers a wider range than the notebook asks for, so the tools can cut
out the requested dates. Existing files are skipped: delete offline_data/ to re-download everything.
Not part of the exercises.
"""
import json
import time

import pandas as pd
import requests

import offline
import solutions
import tools
from offline import OFFLINE_DATA, META

offline.ONLINE = True   # this script is the one place that downloads

OFFLINE_DATA.mkdir(exist_ok=True)
PLACES = ["Bern", "Geneva", "Lugano", "Zurich", "Jungfraujoch", "Basel", "Davos", "Sion"]
ERA5_PLACES = ["Bern", "Geneva", "Lugano", "Zurich", "Jungfraujoch"]
STATIONS = ["ber", "gve", "lug", "sma", "jun"]
START, END = "1991-01-01", "2025-12-31"

meta = json.loads(META.read_text()) if META.exists() else {}


def get_json(url: str, params: dict) -> dict:
    """tools.get_json, but wait and retry when Open-Meteo says "rate limit" (HTTP 429)."""
    for attempt in range(5):
        try:
            return tools.get_json(url, params)
        except RuntimeError as e:
            if not str(e).startswith("429"):
                raise
            print("  rate limit, waiting 65 s ...")
            time.sleep(65)
    raise RuntimeError(f"still rate-limited: {url}")


def done(name: str) -> bool:
    return (OFFLINE_DATA / name).exists()


def daily(url: str, params: dict, name: str) -> None:
    """Save an Open-Meteo daily table as offline_data/<name> and record its units and grid cell."""
    if done(name) and name in meta:
        return
    if done(name):   # table from an older run: one day is enough to get the units and grid cell
        data = get_json(url, {**params, "end_date": params["start_date"]})
    else:
        data = get_json(url, params)
        pd.DataFrame(data["daily"]).rename(columns={"time": "date"}).to_csv(OFFLINE_DATA / name, index=False)
        print(f"{name}: {len(data['daily']['time'])} rows")
    meta[name] = offline.daily_info(data)
    META.write_text(json.dumps(meta, indent=1, ensure_ascii=False))


# Geocoding: the first hit for each place, keyed by lower-case name
places = json.loads((OFFLINE_DATA / "geocode.json").read_text()) if done("geocode.json") else {}
for place in [p for p in PLACES if p.lower() not in places]:
    hit = get_json("https://geocoding-api.open-meteo.com/v1/search",
                   {"name": place, "count": 1, "language": "en"})["results"][0]
    places[place.lower()] = {k: hit.get(k) for k in ["name", "country", "admin1", "latitude", "longitude", "elevation"]}
(OFFLINE_DATA / "geocode.json").write_text(json.dumps(places, indent=1, ensure_ascii=False))

# ERA5: all variables the notebook uses, 1991-2025, same filename pattern as get_daily_weather
variables = ["precipitation_sum", "temperature_2m_max", "temperature_2m_mean", "temperature_2m_min"]
assert set(variables) <= set(tools.ERA5_VARIABLES)
for place in ERA5_PLACES:
    lat, lon = places[place.lower()]["latitude"], places[place.lower()]["longitude"]
    daily("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": lat, "longitude": lon, "start_date": START, "end_date": END,
        "daily": ",".join(variables), "models": "era5", "timezone": "auto"},
        f"era5_{lat:.2f}_{lon:.2f}_{START}_{END}_{'-'.join(variables)}.csv")

# MeteoSwiss stations: the raw file format, cut to the four columns and to 1991+ (6 MB -> <1 MB)
for code in STATIONS:
    name = f"ogd-smn_{code}_d_historical.csv"
    if done(name):
        continue
    r = requests.get(f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/{code}/{name}", timeout=120)
    r.raise_for_status()
    (OFFLINE_DATA / name).write_bytes(r.content)
    df = pd.read_csv(OFFLINE_DATA / name, sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
    df = df[["station_abbr", "reference_timestamp", "tre200dx", "tre200dn", "tre200d0", "rre150d0"]]
    df = df[pd.to_datetime(df.reference_timestamp, format="%d.%m.%Y %H:%M") >= START]
    df.to_csv(OFFLINE_DATA / name, sep=";", encoding="cp1252", index=False)
    print(f"{name}: {len(df)} rows")

# Small global series: the tools write them to data/, copy them over
for tool, args, name in [(solutions.get_co2_record, (), "co2_mauna_loa.csv"),
                         (solutions.get_global_temperature_anomaly, (), "gistemp_global.csv")]:
    if done(name):
        continue
    tool(*args)
    pd.read_csv(tools.DATA / name).to_csv(OFFLINE_DATA / name, index=False)
    print(f"{name}: copied")
