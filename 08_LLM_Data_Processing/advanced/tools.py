"""Tools for the climate agent: ordinary Python functions.

The agent can only do what these functions do. Each function:
  - has type hints and a docstring with an "Args:" section (the LLM reads these),
  - returns a SHORT text summary (the LLM's context window is limited),
  - saves the full data to data/ so you (or generated code) can work with it.

All sources are open and need no account or API key.

Offline by default: the tools read from local_data/ (committed to the repo), so a room full of
people does not hit the APIs' rate limits. Set tools.ONLINE = True to download anything else live.
"""
import json
from pathlib import Path

import pandas as pd
import requests

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)
LOCAL = ROOT / "local_data"   # pre-downloaded copies, refreshed with download_local_data.py
ONLINE = False                 # True: download what local_data/ does not cover

ERA5_VARIABLES = [
    "temperature_2m_max", "temperature_2m_min", "temperature_2m_mean",
    "precipitation_sum", "snowfall_sum", "wind_speed_10m_max",
    "sunshine_duration", "et0_fao_evapotranspiration",
]


# ---------------------------------------------------------------- helpers
# Not tools: the agent never sees these. Reuse them when you write your own tool.

def get_json(url: str, params: dict | None = None) -> dict:
    """GET a URL and return the JSON body, with a readable error message."""
    r = requests.get(url, params=params, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"{r.status_code} from {r.url}: {r.text[:300]}")
    return r.json()


def save_and_summarise(df: pd.DataFrame, filename: str, source: str, **info) -> str:
    """Save a table to data/<filename> and return a short JSON summary for the LLM."""
    df.to_csv(DATA / filename, index=False)
    numeric = df.select_dtypes("number")
    summary = {
        "file": filename,
        "source": source,
        **info,
        "rows": len(df),
        "columns": list(df.columns),
        "first_row": df.iloc[0].astype(str).to_dict() if len(df) else None,
        "last_row": df.iloc[-1].astype(str).to_dict() if len(df) else None,
        "missing_values": {c: int(n) for c, n in df.isna().sum().items() if n},
        "stats": numeric.describe().loc[["min", "mean", "max"]].round(2).to_dict(),
    }
    return json.dumps(summary, ensure_ascii=False, default=str)


def find_local(filename: str, prefix: str | None = None, columns: list[str] = (),
               start_date: str | None = None, end_date: str | None = None) -> pd.DataFrame | None:
    """Look in local_data/ for <filename>, or any <prefix>*.csv with the columns and dates asked for."""
    candidates = [LOCAL / filename] + (sorted(LOCAL.glob(f"{prefix}*.csv")) if prefix else [])
    for path in candidates:
        if not path.exists():
            continue
        df = pd.read_csv(path)
        if not set(columns) <= set(df.columns):
            continue
        if start_date:
            if df["date"].min() > start_date or df["date"].max() < end_date:
                continue
            df = df[(df["date"] >= start_date) & (df["date"] <= end_date)]
        if columns:
            df = df[["date", *columns]] if "date" in df else df[list(columns)]
        return df
    return None


def require_online(what: str) -> None:
    """Stop with a helpful message if we are offline and local_data/ has no copy."""
    if not ONLINE:
        available = sorted(p.name for p in LOCAL.glob("*.csv"))
        raise RuntimeError(f"{what} is not in the local data and live downloads are off "
                           f"(tools.ONLINE = False). Local files: {available}")


def load(filename: str) -> pd.DataFrame:
    """Load a CSV that a tool saved in data/ (filename only, no folders)."""
    path = DATA / Path(filename).name
    if not path.exists():
        available = sorted(p.name for p in DATA.glob("*.csv"))
        raise FileNotFoundError(f"{filename} not found. Available files: {available}")
    df = pd.read_csv(path)
    if "date" in df:
        df["date"] = pd.to_datetime(df["date"])
    return df


# ---------------------------------------------------------------- data tools

def geocode(place: str) -> str:
    """Find the coordinates of a place (city, village, mountain, ...) anywhere in the world.

    Args:
        place: Name of the place, e.g. "Bern" or "Jungfraujoch".
    """
    local = json.loads((LOCAL / "geocode.json").read_text(encoding="utf-8"))
    if place.strip().lower() in local:
        return json.dumps([local[place.strip().lower()]], ensure_ascii=False)
    if not ONLINE:
        raise RuntimeError(f"{place!r} is not in the local data and live downloads are off "
                           f"(tools.ONLINE = False). Known places: {sorted(local)}")
    data = get_json("https://geocoding-api.open-meteo.com/v1/search",
                    {"name": place, "count": 3, "language": "en"})
    if not data.get("results"):
        return f"No place found for {place!r}. Try another spelling or a nearby town."
    keys = ["name", "country", "admin1", "latitude", "longitude", "elevation"]
    return json.dumps([{k: r.get(k) for k in keys} for r in data["results"]], ensure_ascii=False)


def get_daily_weather(latitude: float, longitude: float, start_date: str, end_date: str,
                      variables: list[str]) -> str:
    """Download past daily weather from the ERA5 reanalysis (1940 until a few days ago).

    ERA5 is a gridded reconstruction (~25 km cells), not a station measurement.
    The full table is saved to data/; this returns the filename and a short summary.

    Args:
        latitude: Latitude in decimal degrees.
        longitude: Longitude in decimal degrees.
        start_date: First day, YYYY-MM-DD.
        end_date: Last day, YYYY-MM-DD.
        variables: Daily variables, any of: temperature_2m_max, temperature_2m_min, temperature_2m_mean, precipitation_sum, snowfall_sum, wind_speed_10m_max, sunshine_duration, et0_fao_evapotranspiration.
    """
    unknown = set(variables) - set(ERA5_VARIABLES)
    if unknown:
        raise ValueError(f"Unknown variables {sorted(unknown)}. Choose from {ERA5_VARIABLES}.")
    filename = f"era5_{latitude:.2f}_{longitude:.2f}_{start_date}_{end_date}_{'-'.join(sorted(variables))}.csv"
    source = "ERA5 reanalysis via Open-Meteo (CC BY 4.0)"
    local = find_local(filename, prefix=f"era5_{latitude:.2f}_{longitude:.2f}_",
                       columns=variables, start_date=start_date, end_date=end_date)
    if local is not None:
        return save_and_summarise(local, filename, source=f"{source} [local copy]")
    require_online(f"ERA5 at {latitude:.2f}, {longitude:.2f} for {start_date} to {end_date}")
    data = get_json("https://archive-api.open-meteo.com/v1/archive", {
        "latitude": latitude, "longitude": longitude,
        "start_date": start_date, "end_date": end_date,
        "daily": ",".join(variables), "models": "era5", "timezone": "auto",
    })
    df = pd.DataFrame(data["daily"]).rename(columns={"time": "date"})
    return save_and_summarise(
        df, filename, source=source,
        units=data["daily_units"],
        grid_cell={"latitude": data["latitude"], "longitude": data["longitude"],
                   "elevation_m": data["elevation"]},
    )


# ---------------------------------------------------------------- analysis tools

def count_days_above(filename: str, column: str, threshold: float) -> str:
    """Count, for each year, the days on which a column is at or above a threshold.

    Example: hot days = days with temperature_2m_max >= 30.
    Years with missing days are flagged, so you do not compare incomplete years.

    Args:
        filename: CSV file in data/ created by a data tool.
        column: Column to test, e.g. temperature_2m_max.
        threshold: Threshold value, in the column's unit.
    """
    df = load(filename)
    year = df["date"].dt.year
    result = pd.DataFrame({
        "days_at_or_above": (df[column] >= threshold).groupby(year).sum(),
        "days_with_data": df[column].notna().groupby(year).sum(),
    })
    days_in_year = [pd.Timestamp(y, 12, 31).dayofyear for y in result.index]
    result["complete"] = result.days_with_data == days_in_year
    return result.to_json(orient="index")


def yearly_statistic(filename: str, column: str, statistic: str) -> str:
    """Compute one statistic per year for a column (e.g. annual precipitation total).

    Args:
        filename: CSV file in data/ created by a data tool.
        column: Column name, e.g. precipitation_sum.
        statistic: One of "mean", "sum", "min", "max".
    """
    if statistic not in ("mean", "sum", "min", "max"):
        raise ValueError('statistic must be "mean", "sum", "min" or "max".')
    df = load(filename)
    grouped = df[column].groupby(df["date"].dt.year)
    result = pd.DataFrame({statistic: grouped.agg(statistic).round(2),
                           "days_with_data": grouped.count()})
    return result.to_json(orient="index")


CORE_TOOLS = [geocode, get_daily_weather, count_days_above, yearly_statistic]
