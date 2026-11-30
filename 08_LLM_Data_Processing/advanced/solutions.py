"""Solutions for Exercise 1: more data tools, all open sources without login.

Try writing your own first. Each tool follows the same recipe:
  1. type hints + docstring with "Args:"  (this is what the LLM reads)
  2. fetch data with get_json() or pandas
  3. return save_and_summarise(...)       (full data to data/, short summary to the LLM)
"""
import json
import re
from io import StringIO

import pandas as pd
import requests

from tools import DATA, LOCAL, find_local, get_json, require_online, save_and_summarise


def get_climate_projection(latitude: float, longitude: float, start_date: str, end_date: str,
                           variables: list[str], models: list[str]) -> str:
    """Download daily climate model simulations (CMIP6 HighResMIP, 1950-2050) for a location.

    These are model simulations, not observations: compare periods (e.g. 30-year means)
    and models, not individual days. Columns are named <variable>_<model>.

    Args:
        latitude: Latitude in decimal degrees.
        longitude: Longitude in decimal degrees.
        start_date: First day, YYYY-MM-DD (from 1950-01-01).
        end_date: Last day, YYYY-MM-DD (until 2050-12-31).
        variables: Daily variables, e.g. temperature_2m_max, temperature_2m_min, temperature_2m_mean, precipitation_sum.
        models: One or more of EC_Earth3P_HR, MPI_ESM1_2_XR, CMCC_CM2_VHR4, FGOALS_f3_H, HiRAM_SIT_HR, MRI_AGCM3_2_S, NICAM16_8S.
    """
    filename = f"cmip6_{latitude:.2f}_{longitude:.2f}_{start_date}_{end_date}.csv"
    source = "CMIP6 HighResMIP via Open-Meteo climate API (CC BY 4.0)"
    local = find_local(filename, prefix=f"cmip6_{latitude:.2f}_{longitude:.2f}_",
                       columns=[f"{v}_{m}" for v in variables for m in models],
                       start_date=start_date, end_date=end_date)
    if local is not None:
        return save_and_summarise(local, filename, source=f"{source} [local copy]")
    require_online(f"CMIP6 {models} at {latitude:.2f}, {longitude:.2f} for {start_date} to {end_date}")
    data = get_json("https://climate-api.open-meteo.com/v1/climate", {
        "latitude": latitude, "longitude": longitude, "start_date": start_date,
        "end_date": end_date, "daily": ",".join(variables), "models": ",".join(models),
    })
    df = pd.DataFrame(data["daily"]).rename(columns={"time": "date"})
    if len(models) == 1:   # single model: add the model name so columns are always <variable>_<model>
        df = df.rename(columns={v: f"{v}_{models[0]}" for v in variables})
    return save_and_summarise(df, filename, source=source,
                              grid_cell={"latitude": data["latitude"], "longitude": data["longitude"]})


def get_meteoswiss_station(station: str, start_date: str, end_date: str) -> str:
    """Download daily measurements from a MeteoSwiss weather station (open data, homogenized not guaranteed).

    Columns are renamed to match the ERA5 tool, so you can compare station vs. reanalysis.

    Args:
        station: 3-letter station code, e.g. BER (Bern), SMA (Zurich), GVE (Geneva), LUG (Lugano), SIO (Sion), DAV (Davos), JUN (Jungfraujoch).
        start_date: First day, YYYY-MM-DD.
        end_date: Last day, YYYY-MM-DD (the historical file ends on 31 Dec of last year).
    """
    code = station.lower()
    raw = DATA / f"ogd-smn_{code}_d_historical.csv"
    url = f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/{code}/{raw.name}"
    if (LOCAL / raw.name).exists():          # local copy: 1991 onwards
        raw = LOCAL / raw.name
    elif not raw.exists():                   # 6 MB per station: download once, then reuse
        require_online(f"MeteoSwiss station {station}")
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
    local = find_local("co2_mauna_loa.csv")
    if local is not None:
        return save_and_summarise(local, "co2_mauna_loa.csv", source=f"NOAA GML: {url} [local copy]")
    require_online("The CO2 record")
    df = pd.read_csv(url, comment="#")
    return save_and_summarise(df, "co2_mauna_loa.csv", source=f"NOAA GML: {url}", units={"mean": "ppm"})


def get_global_temperature_anomaly() -> str:
    """Download the global mean surface temperature anomaly (°C vs. 1951-1980, since 1880).

    Column J-D is the annual (January-December) mean.
    """
    url = "https://data.giss.nasa.gov/gistemp/tabledata_v4/GLB.Ts+dSST.csv"
    local = find_local("gistemp_global.csv")
    if local is not None:
        return save_and_summarise(local, "gistemp_global.csv", source=f"NASA GISTEMP v4: {url} [local copy]")
    require_online("GISTEMP")
    df = pd.read_csv(url, skiprows=1, na_values="***")
    return save_and_summarise(df[["Year", "J-D"]], "gistemp_global.csv", source=f"NASA GISTEMP v4: {url}",
                              units={"J-D": "°C anomaly vs 1951-1980"})


def get_river_discharge(latitude: float, longitude: float, start_date: str, end_date: str) -> str:
    """Download modelled daily river discharge (GloFAS, from 1984) at the river cell nearest to a point.

    Args:
        latitude: Latitude in decimal degrees (close to a river).
        longitude: Longitude in decimal degrees.
        start_date: First day, YYYY-MM-DD.
        end_date: Last day, YYYY-MM-DD.
    """
    filename = f"glofas_{latitude:.2f}_{longitude:.2f}_{start_date}_{end_date}.csv"
    source = "GloFAS via Open-Meteo flood API (CC BY 4.0)"
    local = find_local(filename, prefix=f"glofas_{latitude:.2f}_{longitude:.2f}_",
                       columns=["river_discharge"], start_date=start_date, end_date=end_date)
    if local is not None:
        return save_and_summarise(local, filename, source=f"{source} [local copy]")
    require_online(f"GloFAS at {latitude:.2f}, {longitude:.2f} for {start_date} to {end_date}")
    data = get_json("https://flood-api.open-meteo.com/v1/flood", {
        "latitude": latitude, "longitude": longitude, "start_date": start_date,
        "end_date": end_date, "daily": "river_discharge"})
    df = pd.DataFrame(data["daily"]).rename(columns={"time": "date"})
    return save_and_summarise(df, filename, source=source, units=data["daily_units"],
                              river_cell={"latitude": data["latitude"], "longitude": data["longitude"]})


def search_pangaea(query: str, max_results: int = 5) -> str:
    """Search PANGAEA, an open archive of published Earth and environmental science datasets.

    Args:
        query: Search words, e.g. "glacier mass balance Switzerland".
        max_results: Number of datasets to return.
    """
    require_online("PANGAEA search")
    data = get_json("https://www.pangaea.de/advanced/search.php", {"q": query, "count": max_results})
    hits = []
    for r in data["results"]:
        citation = re.search(r'class="citation">(.*?)</div>', r["html"], flags=re.S)
        text = re.sub(r"<[^>]+>", "", citation.group(1)) if citation else ""
        hits.append({"doi": r["URI"].replace("doi:", ""), "citation": " ".join(text.split())})
    return json.dumps(hits, ensure_ascii=False)


def download_pangaea(doi: str) -> str:
    """Download a PANGAEA dataset table by DOI (only open datasets; some need a login).

    Args:
        doi: Dataset DOI, e.g. 10.1594/PANGAEA.930153.
    """
    doi = doi.removeprefix("https://doi.org/").removeprefix("doi:")
    local = find_local(f"pangaea_{doi.split('.')[-1]}.csv")
    if local is not None:
        return save_and_summarise(local, f"pangaea_{doi.split('.')[-1]}.csv", source=f"https://doi.org/{doi} [local copy]")
    require_online(f"PANGAEA dataset {doi}")
    r = requests.get(f"https://doi.pangaea.de/{doi}?format=textfile", timeout=120)
    if r.status_code != 200 or "*/" not in r.text:
        raise RuntimeError(f"Could not download {doi} (status {r.status_code}); it may need a login.")
    header, table = r.text.split("*/", 1)
    citation = re.search(r"Citation:\s*(.+)", header)
    df = pd.read_csv(StringIO(table.strip()), sep="\t")
    return save_and_summarise(df, f"pangaea_{doi.split('.')[-1]}.csv",
                              source=citation.group(1).strip() if citation else f"https://doi.org/{doi}")


EXTRA_TOOLS = [get_climate_projection, get_meteoswiss_station, get_co2_record,
               get_global_temperature_anomaly, get_river_discharge, search_pangaea, download_pangaea]
