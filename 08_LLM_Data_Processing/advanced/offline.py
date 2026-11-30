"""Offline mode: the tools read pre-downloaded data from offline_data/ instead of calling the APIs.

You do not need to read this file for the session. It exists because a full classroom shares one
IP address, and the free APIs (Open-Meteo in particular) block it after a few large requests.

    offline.ONLINE = True     # allow live downloads for anything offline_data/ does not cover

offline_data/ is filled by the instructor with download_offline_data.py.
"""
import json
from pathlib import Path

import pandas as pd
import requests

ONLINE = False
OFFLINE_DATA = Path(__file__).resolve().parent / "offline_data"
META = OFFLINE_DATA / "meta.json"   # units and grid cell of each Open-Meteo file (the CSVs cannot hold them)


def require_online(what: str) -> None:
    """Stop with a message the agent can pass on: what is missing and what is available."""
    if not ONLINE:
        available = sorted(p.name for p in OFFLINE_DATA.glob("*.csv"))
        raise RuntimeError(f"{what} is not in the offline data and live downloads are off "
                           f"(offline.ONLINE = False). Offline files: {available}")


def fetch_daily(url: str, params: dict, prefix: str, columns: list[str]) -> tuple[pd.DataFrame, dict]:
    """A daily Open-Meteo table: cut from an offline file if one covers the request, else downloaded.

    Returns the table ("date" + columns) and extra info for the summary (units, grid cell).
    """
    start, end = params["start_date"], params["end_date"]
    meta = json.loads(META.read_text()) if META.exists() else {}
    for path in sorted(OFFLINE_DATA.glob(f"{prefix}*.csv")):
        df = pd.read_csv(path)
        if set(columns) <= set(df.columns) and df["date"].min() <= start and df["date"].max() >= end:
            df = df.loc[(df["date"] >= start) & (df["date"] <= end), ["date", *columns]]
            info = dict(meta.get(path.name, {}))
            if "units" in info:   # only the requested columns, as a live download would report
                info["units"] = {k: v for k, v in info["units"].items() if k in ("time", *columns)}
            return df, {**info, "copy": "pre-downloaded (offline_data/)"}

    require_online(f"{prefix.rstrip('_')} from {start} to {end}")
    r = requests.get(url, params=params, timeout=60)
    if r.status_code != 200:
        raise RuntimeError(f"{r.status_code} from {r.url}: {r.text[:300]}")
    data = r.json()
    return pd.DataFrame(data["daily"]).rename(columns={"time": "date"}), daily_info(data)


def daily_info(data: dict) -> dict:
    """Units and grid cell from an Open-Meteo answer (also stored in meta.json for offline files)."""
    return {"units": data.get("daily_units"),
            "grid_cell": {"latitude": data.get("latitude"), "longitude": data.get("longitude"),
                          "elevation_m": data.get("elevation")}}


def local_table(filename: str) -> pd.DataFrame | None:
    """A whole offline table (CO2, GISTEMP), or None if it should be downloaded."""
    if (OFFLINE_DATA / filename).exists():
        return pd.read_csv(OFFLINE_DATA / filename)
    require_online(filename)
    return None


def local_place(place: str) -> list | None:
    """Coordinates of a place from offline_data/geocode.json, or None if it should be looked up online."""
    places = json.loads((OFFLINE_DATA / "geocode.json").read_text(encoding="utf-8"))
    key = place.strip().lower()
    if key in places:
        return [places[key]]
    if not ONLINE:
        raise RuntimeError(f"{place!r} is not in the offline data and live downloads are off "
                           f"(offline.ONLINE = False). Known places: {sorted(places)}")
    return None


def station_file(name: str) -> Path | None:
    """Offline MeteoSwiss station file (from 1991), or None if it should be downloaded."""
    if (OFFLINE_DATA / name).exists():
        return OFFLINE_DATA / name
    require_online(f"MeteoSwiss file {name}")
    return None
