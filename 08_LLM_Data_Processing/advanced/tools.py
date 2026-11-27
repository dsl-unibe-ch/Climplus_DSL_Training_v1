"""Ordinary Python functions"""
from pathlib import Path
from urllib.parse import urlparse
import json
import requests
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import xarray as xr
import re

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
OUTPUT = ROOT / 'outputs'
DATA.mkdir(exist_ok=True)
OUTPUT.mkdir(exist_ok=True)
STAC = 'https://data.geo.admin.ch/api/stac/v1/collections/ch.meteoschweiz.ogd-smn/items'
STATIONS = {'BER': 'Bern/Zollikofen', 
            'LUG': 'Lugano', 
            'GVE': 'Geneva/Cointrin', 
            'DAV': 'Davos'}
VARIABLES = {'mean_temperature': ('tre200d0', '°C'), 
             'max_temperature': ('tre200dx', '°C'), 
             'precipitation': ('rre150d0', 'mm')}
INDICATORS = ('hot_days', 'mean_temperature', 'precipitation')

def local_file(filename, folder=None):
    """
    Return the local path to a file in the data or outputs folder.
    Args:
        filename: Name of the file to locate.
        folder: Optional folder to look in, defaults to DATA.

    Returns:
        Path object pointing to the local file.
    Raises:
        ValueError: If the filename is invalid or the file does not exist.
    """
    folder = DATA if folder is None else folder
    if Path(filename).name != filename or filename in ('', '.', '..'):
        raise ValueError('Use a filename only, inside data/ or outputs/.')
    path = folder / filename
    if not path.is_file() or path.is_symlink():
        raise ValueError(f'File not found or not permitted: {path.name}')
    return path

def discover_data() -> str:
    """
    List supported climate sources, stations, variables and local files.
    Returns:
        JSON string containing the supported climate sources, stations, variables, and local files.
    """
    return json.dumps({'MeteoSwiss': {'stations': STATIONS, 
                                      'daily_variables': VARIABLES,
                                      'access': 'download_station_year; raw observations, not homogenized climate trends'},
                                      'C2SM': {'catalogue': 'https://c2sm.github.io/datasets/', 'extraction': 'https://zephyr.ethz.ch/',
                                      'access': 'Manually export a small NetCDF subset and put it in data/; no automated Zephyr access'},
                                      'local_files': sorted(p.name for p in DATA.iterdir() if p.suffix in ('.csv', '.nc'))}, ensure_ascii=False)

def download_station_history(station: str) -> str:
    """Download historical daily observations for a MeteoSwiss station."""

    station = station.lower()
    if station.upper() not in STATIONS:
        raise ValueError("Invalid station")

    name = f"ogd-smn_{station}_d_historical.csv"
    url = f"https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/{station}/{name}"
    path = DATA / name

    # Download only if the file is not already available locally.
    if not path.exists():
        response = requests.get(url, timeout=60)
        response.raise_for_status()
        path.write_bytes(response.content)

    return json.dumps({
        "filename": name,
        "source": "MeteoSwiss",
        "url": url
    })

def get_station_year(station: str, year: int) -> pd.DataFrame:
    """Load historical observations for one station and year.

    Args:
        station: Station identifier.
        year: Year to filter the observations.

    Returns:
        DataFrame containing the observations for the specified station and year.
    """

    station = station.lower()
    path = DATA / f"ogd-smn_{station}_d_historical.csv"

    if not path.exists():
        download_station_history(station)

    df = pd.read_csv(path, sep=";", encoding="latin1")

    df["reference_timestamp"] = pd.to_datetime(
        df["reference_timestamp"],
        format="%d.%m.%Y %H:%M"
    )

    return df[df["reference_timestamp"].dt.year == year].copy()

def read_station(filename):
    """Read a station CSV file and normalize the date column.

    Args:
        filename: CSV filename from data/.

    Returns:
        DataFrame with a normalized 'date' column and one row per day.
    """
    df = pd.read_csv(local_file(filename), sep=';', encoding='cp1252', na_values=['-', ''])
    date_col = next((c for c in ['reference_timestamp', 'date'] if c in df), None)
    if date_col is None:
        raise ValueError(f'No recognized date column. Columns: {list(df.columns)}')
    dates = pd.to_datetime(df[date_col], dayfirst=True, errors='coerce')
    if dates.isna().any():
        raise ValueError(f'{dates.isna().sum()} unparseable timestamps; inspect the CSV.')
    df['date'] = dates.dt.normalize()
    if df.date.duplicated().any():
        raise ValueError('Duplicate dates: expected one daily observation per file.')
    return df

def inspect_data(filename: str) -> str:
    """Inspect a downloaded station CSV or a local NetCDF file before processing.

    Args:
        filename: Filename from data/.
    Returns:
        JSON string summarizing the dataset, including row count, date range, columns, and missing values for CSV files, or dimensions and variables for NetCDF files.
    """
    path = local_file(filename)
    if path.suffix == '.nc':
        with xr.open_dataset(path) as ds:
            info = {k: {'dimensions': list(v.dims), 'units': v.attrs.get('units', 'unknown')} for k,v in ds.data_vars.items()}
            return json.dumps({'dimensions': dict(ds.sizes), 'variables': info, 'coordinates': list(ds.coords)})
    df = read_station(filename)
    return json.dumps({'rows': len(df), 'start': str(df.date.min()), 'end': str(df.date.max()), 'columns': list(df.columns), 'missing': df.isna().sum().to_dict()}, default=int)

def annual_indicator(filename: str, year: int, indicator: str) -> dict:
    """Calculate an annual climate indicator for a station.
    
    Args:
        filename: CSV filename from data/.
        year: Year for which to calculate the indicator.
        indicator: One of INDICATORS "hot_days", "mean_temperature", or "precipitation".

    Returns:
        Dictionary containing the filename, year, indicator, calculated value, unit, and number of valid days.
    """

    if indicator not in INDICATORS:
        raise ValueError("Unknown indicator")

    variable = "max_temperature" if indicator == "hot_days" else indicator
    column, unit = VARIABLES[variable]

    df = read_station(filename)

    # Select daily observations for the requested year.
    df = df[df["date"].dt.year == year]

    # Check that every day has a valid measurement.
    dates = pd.date_range(f"{year}-01-01", f"{year}-12-31")

    if df["date"].duplicated().any():
        raise ValueError("Duplicate dates found")

    values = pd.to_numeric(
        df.set_index("date")[column], errors="coerce"
    ).reindex(dates)

    if values.isna().any():
        raise ValueError(f"Missing observations for {year}")

    if indicator == "precipitation" and (values < 0).any():
        raise ValueError("Negative precipitation detected")

    # Calculate the indicator.
    if indicator == "hot_days":
        value = (values >= 30).sum()
        unit = "days"
    elif indicator == "precipitation":
        value = values.sum()
    else:
        value = values.mean()

    return {
        "filename": filename,
        "year": year,
        "indicator": indicator,
        "value": round(float(value), 3),
        "unit": unit,
        "valid_days": len(values)
    }

def save_result(result: dict) -> str:
    """Save an indicator result to CSV, updating existing entries.
    
    Args:
        result: Dictionary containing the filename, year, indicator, calculated value, unit, and number of valid days.

    Returns:
        Relative path to the CSV file where the result was saved.
    """

    path = OUTPUT / "results.csv"
    path.parent.mkdir(parents=True, exist_ok=True)

    df = pd.DataFrame([result])
    previous = pd.read_csv(path) if path.exists() else pd.DataFrame()

    combined = pd.concat([previous, df], ignore_index=True)

    # Replace an earlier result for the same station, year and indicator.
    combined = combined.drop_duplicates(
        subset=["filename", "year", "indicator"],
        keep="last"
    )

    combined.to_csv(path, index=False)

    return str(path.relative_to(ROOT))

def plot_results(indicator: str) -> str:
    """Plot computed station results, not numbers generated by the LLM.

    Args:
        indicator: One of INDICATORS: hot_days, mean_temperature or precipitation.

    Returns:
        Relative path to the generated plot image.
    """
    if indicator not in INDICATORS:
        raise ValueError('Unknown indicator.')
    df = pd.read_csv(local_file('results.csv', OUTPUT))
    df = df[df.indicator == indicator]
    if df.empty:
        raise ValueError('No computed results for this indicator.')
    fig, ax = plt.subplots(figsize=(9, 4))
    labels = [f'{f.replace("ogd-smn_", "").split("_")[0]} {y}' for f,y in zip(df.filename, df.year)]
    ax.bar(labels, df.value)
    ax.set_ylabel(df.unit.iloc[0]); ax.set_title(indicator.replace('_',' ')); ax.tick_params(axis='x', rotation=30)
    fig.tight_layout(); path = OUTPUT / f'{indicator}.png'; fig.savefig(path); plt.close(fig)
    return str(path.relative_to(ROOT))

def netcdf_summary(filename: str, variable: str) -> str:
    """Describe finite values of a SMALL local C2SM NetCDF subset. No unit conversion or climate inference.

    Args:
        filename: NetCDF filename in data/.
        variable: Exact variable name from inspect_data.
    """
    import numpy as np
    with xr.open_dataset(local_file(filename)) as ds:
        if variable not in ds.data_vars:
            raise ValueError(f'Unknown variable {variable}; available: {list(ds.data_vars)}')
        v = ds[variable]
        if v.size > 1_000_000:
            raise ValueError('Subset too large for workshop. Export a smaller region/time range using Zephyr.')
        a = v.values
        finite = a[np.isfinite(a)]
        if not finite.size:
            raise ValueError('No finite values found.')
        return json.dumps({'variable': variable, 'units': v.attrs.get('units','unknown'), 'count': int(finite.size), 'missing_or_nonfinite': int(a.size-finite.size), 'minimum': float(finite.min()), 'maximum': float(finite.max()), 'unweighted_sample_mean': float(finite.mean()), 'warning': 'Descriptive mean over all samples, not an area-weighted or time-weighted climate statistic.'})

def save_report(text: str) -> str:
    """Save the research report including sources, methods, limitations and failed steps.

    Args:
        text: Markdown report text.
    """
    (OUTPUT / 'report.md').write_text(text, encoding='utf-8')
    return str((OUTPUT / 'report.md').relative_to(ROOT))
