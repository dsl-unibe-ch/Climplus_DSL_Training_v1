"""Refresh the local copies in local_data/ (run by the instructor before the course, needs internet).

    uv run python download_local_data.py

The tools read these files instead of calling the APIs (tools.ONLINE = False), so a full room
does not hit rate limits. Each file covers a wider range than the notebook asks for, so the tools can
cut out the requested dates. Not part of the exercises.
"""
import json
import time

import pandas as pd
import requests

import solutions
import tools
from tools import LOCAL, ERA5_VARIABLES

tools.ONLINE = True   # this script is the one place that downloads

LOCAL.mkdir(exist_ok=True)
PLACES = ["Bern", "Geneva", "Lugano", "Zurich", "Jungfraujoch", "Basel", "Davos", "Sion"]
ERA5_PLACES = ["Bern", "Geneva", "Lugano", "Zurich", "Jungfraujoch"]
STATIONS = ["ber", "gve", "lug", "sma", "jun"]
START, END = "1991-01-01", "2025-12-31"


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
    """Skip files that already exist (delete local_data/ to refresh everything)."""
    return (LOCAL / name).exists()


def save(df: pd.DataFrame, name: str) -> None:
    df.to_csv(LOCAL / name, index=False)
    print(f"{name}: {len(df)} rows")


# Geocoding: the first hit for each place, keyed by lower-case name
places = json.loads((LOCAL / "geocode.json").read_text()) if done("geocode.json") else {}
for place in [p for p in PLACES if p.lower() not in places]:
    hit = get_json("https://geocoding-api.open-meteo.com/v1/search",
                   {"name": place, "count": 1, "language": "en"})["results"][0]
    places[place.lower()] = {k: hit.get(k) for k in ["name", "country", "admin1", "latitude", "longitude", "elevation"]}
(LOCAL / "geocode.json").write_text(json.dumps(places, indent=1, ensure_ascii=False))

# ERA5: all variables the notebook uses, 1991-2025, same filename pattern as get_daily_weather
variables = ["precipitation_sum", "temperature_2m_max", "temperature_2m_mean", "temperature_2m_min"]
assert set(variables) <= set(ERA5_VARIABLES)
for place in ERA5_PLACES:
    lat, lon = places[place.lower()]["latitude"], places[place.lower()]["longitude"]
    name = f"era5_{lat:.2f}_{lon:.2f}_{START}_{END}_{'-'.join(variables)}.csv"
    if done(name):
        continue
    data = get_json("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": lat, "longitude": lon, "start_date": START, "end_date": END,
        "daily": ",".join(variables), "models": "era5", "timezone": "auto"})
    save(pd.DataFrame(data["daily"]).rename(columns={"time": "date"}), name)

# CMIP6 projections for Bern, the two models used in the notebook
bern = places["bern"]
models = ["EC_Earth3P_HR", "MPI_ESM1_2_XR"]
data = get_json("https://climate-api.open-meteo.com/v1/climate", {
    "latitude": bern["latitude"], "longitude": bern["longitude"], "start_date": "1991-01-01",
    "end_date": "2050-12-31", "daily": "temperature_2m_max,precipitation_sum", "models": ",".join(models)})
save(pd.DataFrame(data["daily"]).rename(columns={"time": "date"}),
     f"cmip6_{bern['latitude']:.2f}_{bern['longitude']:.2f}_1991-01-01_2050-12-31.csv")

# GloFAS river discharge at Bern
data = get_json("https://flood-api.open-meteo.com/v1/flood", {
    "latitude": bern["latitude"], "longitude": bern["longitude"], "start_date": START, "end_date": END,
    "daily": "river_discharge"})
save(pd.DataFrame(data["daily"]).rename(columns={"time": "date"}),
     f"glofas_{bern['latitude']:.2f}_{bern['longitude']:.2f}_{START}_{END}.csv")

# MeteoSwiss stations: the raw file format, cut to the four columns and to 1991+ (6 MB -> <1 MB)
for code in STATIONS:
    name = f"ogd-smn_{code}_d_historical.csv"
    if done(name):
        continue
    r = requests.get(f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/{code}/{name}", timeout=120)
    r.raise_for_status()
    (LOCAL / name).write_bytes(r.content)
    df = pd.read_csv(LOCAL / name, sep=";", encoding="cp1252", dtype=str, keep_default_na=False)
    df = df[["station_abbr", "reference_timestamp", "tre200dx", "tre200dn", "tre200d0", "rre150d0"]]
    df = df[pd.to_datetime(df.reference_timestamp, format="%d.%m.%Y %H:%M") >= START]
    df.to_csv(LOCAL / name, sep=";", encoding="cp1252", index=False)
    print(f"{name}: {len(df)} rows")

# Small global series and the example PANGAEA dataset: the tools write them to data/, copy them over
for tool, args, filename in [(solutions.get_co2_record, (), "co2_mauna_loa.csv"),
                             (solutions.get_global_temperature_anomaly, (), "gistemp_global.csv"),
                             (solutions.download_pangaea, ("10.1594/PANGAEA.930153",), "pangaea_930153.csv")]:
    tool(*args)
    save(pd.read_csv(LOCAL.parent / "data" / filename), filename)
