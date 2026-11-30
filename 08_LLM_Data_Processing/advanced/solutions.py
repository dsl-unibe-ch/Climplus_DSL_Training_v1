"""Solutions for Exercise 1: more data tools, all open sources without login.

Try writing your own first. Each tool follows the same recipe:
  1. type hints + docstring with "Args:"  (this is what the LLM reads)
  2. fetch data with get_json() or pandas
  3. return save_and_summarise(...)       (full data to data/, short summary to the LLM)
"""
import pandas as pd
import requests

import offline
from tools import DATA, get_json, save_and_summarise


def get_meteoswiss_station(station: str, start_date: str, end_date: str) -> str:
    """Download daily measurements from a MeteoSwiss weather station (SwissMetNet open data).

    Point measurements at one station, quality-checked but NOT homogenised: station moves or
    instrument changes can cause jumps, so be careful with long-term trends. Daily max and min
    are the day's highest and lowest values, not averages. Columns are renamed to match the
    ERA5 tool, so you can compare station vs. reanalysis.

    Args:
        station: 3-letter station code, e.g. BER (Bern / Zollikofen), SMA (Zürich / Fluntern), GVE (Genève / Cointrin), LUG (Lugano), SIO (Sion), DAV (Davos), JUN (Jungfraujoch).
        start_date: First day, YYYY-MM-DD.
        end_date: Last day, YYYY-MM-DD (the historical file ends on 31 Dec of last year).
    """
    code = station.lower()
    raw = DATA / f"ogd-smn_{code}_d_historical.csv"
    url = f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/{code}/{raw.name}"
    raw = offline.station_file(raw.name) or raw   # pre-downloaded copy (from 1991), see offline.py
    if not raw.exists():                     # 6 MB per station: download once, then reuse
        r = requests.get(url, timeout=120)
        r.raise_for_status()
        raw.write_bytes(r.content)
    df = pd.read_csv(raw, sep=";", encoding="cp1252", na_values=["-", ""])
    df = pd.DataFrame({
        "date": pd.to_datetime(df.reference_timestamp, format="%d.%m.%Y %H:%M"),
        "temperature_2m_max": df.tre200dx, "temperature_2m_min": df.tre200dn,
        "temperature_2m_mean": df.tre200d0, "precipitation_sum": df.rre150d0,
    })
    df = df[(df.date >= start_date) & (df.date <= end_date)]
    df["date"] = df.date.dt.strftime("%Y-%m-%d")
    return save_and_summarise(df, f"meteoswiss_{code}_{start_date}_{end_date}.csv",
                              source=f"MeteoSwiss open data, station {station.upper()}: {url}")


def get_co2_record() -> str:
    """Download the annual mean atmospheric CO2 concentration at Mauna Loa (ppm, since 1959)."""
    url = "https://gml.noaa.gov/webdata/ccgg/trends/co2/co2_annmean_mlo.csv"
    df = offline.local_table("co2_mauna_loa.csv")  # pre-downloaded copy, see offline.py
    if df is None:
        df = pd.read_csv(url, comment="#")
    return save_and_summarise(df, "co2_mauna_loa.csv", source=f"NOAA GML: {url}", units={"mean": "ppm"})


def get_global_temperature_anomaly() -> str:
    """Download the global mean surface temperature anomaly (°C vs. 1951-1980, since 1880).

    Column J-D is the annual (January-December) mean.
    """
    url = "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv"
    df = offline.local_table("gistemp_global.csv")  # pre-downloaded copy, see offline.py
    if df is None:
        df = pd.read_csv(url, skiprows=1, na_values="***")[["Year", "J-D"]]
    return save_and_summarise(df, "gistemp_global.csv", source=f"NASA GISTEMP v4: {url}",
                              units={"J-D": "°C anomaly vs 1951-1980"})


EXTRA_TOOLS = [get_meteoswiss_station, get_co2_record, get_global_temperature_anomaly]
