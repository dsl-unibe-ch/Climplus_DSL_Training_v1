"""Fetch small real ERA5 subsets into ``10_Climate_data_formats/data/cache/`` and report how long each route takes.

Run from the repository root:

    uv run python 10_Climate_data_formats/scripts/fetch_era5.py                # notebook caches (ARCO 48 h + Icechunk 1 year at Bern)
    uv run python 10_Climate_data_formats/scripts/fetch_era5.py --ch 2022      # + Switzerland box, hourly t2m for one year (~10 MB)
    uv run python 10_Climate_data_formats/scripts/fetch_era5.py --cds 2022     # same box via the Copernicus CDS (needs account, see below)
    uv run python 10_Climate_data_formats/scripts/fetch_era5.py --force        # re-download even if cached

Routes
------
* ARCO-ERA5 (Google Cloud, public Zarr, chunks = one global map per hour)
* Icechunk ERA5 (Earthmover on AWS, public Icechunk/Zarr v3, map-chunked *and* time-chunked copies;
  needs ``icechunk`` and ``numcodecs[pcodec]``, both in pyproject.toml)
* Copernicus Climate Data Store (``cdsapi``; not a project dependency). Setup:
  1. Register/sign in at https://cds.climate.copernicus.eu and accept the Terms of Use on the
     ERA5 dataset page.
  2. At https://cds.climate.copernicus.eu/en/how-to-api, copy the displayed API configuration
     into ``~/.cdsapirc`` (Windows: ``%USERPROFILE%\\.cdsapirc``); it contains the API URL and
     personal access token. Keep the token private.
  3. Run with the optional client added for this run only:
     ``uv run --with "cdsapi>=0.7.7" python 10_Climate_data_formats/scripts/fetch_era5.py --cds 2022``.
  This demo requests the same small 2022 Swiss-box, 2 m temperature subset as Icechunk, then
  downloads it as a local NetCDF file. CDS offers a broader catalogue and lets you select other
  single-level variables, dates and areas; pressure-level products are separate datasets. Each
  request is subject to the catalogue's current limits and queue. Unlike ARCO/Icechunk, CDS is
  not an anonymous cloud store for lazy, chunked reads. This credentialed route is included but
  has not been end-to-end tested in this repository.

ERA5: Copernicus Climate Change Service (C3S) / ECMWF. When publishing analyses made with ERA5,
cite the dataset and follow its current attribution guidance. Example acknowledgement:
``The results contain modified Copernicus Climate Change Service information [YEAR]. Neither the
European Commission nor ECMWF is responsible for any use that may be made of the Copernicus
information or data it contains.`` See https://confluence.ecmwf.int/display/CKB/ERA5%3A+data+documentation.
The cache folder is git-ignored; the notebooks fall back to the cached files when they exist.
"""

import argparse
import os
import sys
import time
from pathlib import Path

import xarray as xr

CACHE = Path(__file__).resolve().parents[1] / "data" / "cache"
BERN = dict(latitude=46.95, longitude=7.45)
CH_BOX = dict(latitude=slice(48.0, 45.5), longitude=slice(5.5, 10.75))   # ERA5 latitude is descending
ARCO = "gs://gcp-public-data-arco-era5/ar/full_37-1h-0p25deg-chunk-1.zarr-v3"


def timed(msg, func):
    t0 = time.perf_counter()
    out = func()
    print(f"{msg}: {time.perf_counter() - t0:.1f} s", flush=True)
    return out


def save(da, path, source):
    da.attrs.update(units="degC", source=source)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(".part")
    da.to_netcdf(tmp)
    tmp.replace(path)
    print(f"saved {path.relative_to(CACHE.parents[1])} ({path.stat().st_size / 1e6:.2f} MB)", flush=True)


def icechunk_t2m(group):
    import icechunk
    storage = icechunk.s3_storage(bucket="earthmover-icechunk-era5", prefix="icechunkV2",
                                  region="us-east-1", anonymous=True)
    session = icechunk.Repository.open(storage).readonly_session("main")
    return xr.open_zarr(session.store, group=group, consolidated=False, chunks=None)["t2m"]


def arco_bern(force):
    path = CACHE / "era5_t2m_bern_2022-07-01_02.nc"
    if path.exists() and not force:
        return print(f"cached {path.name}")
    t2m = xr.open_zarr(ARCO, storage_options={"token": "anon"}, chunks=None)["2m_temperature"]
    da = timed("ARCO: 48 h at Bern (48 global chunks)",
               lambda: t2m.sel(time=slice("2022-07-01", "2022-07-02")).sel(**BERN, method="nearest").load() - 273.15)
    save(da, path, "ERA5 via ARCO-ERA5 (Google Cloud), Copernicus/ECMWF")


def icechunk_bern(force):
    path = CACHE / "era5_t2m_bern_2022.nc"
    if path.exists() and not force:
        return print(f"cached {path.name}")
    t2m = icechunk_t2m("single/temporal")
    da = timed("Icechunk temporal: 1 year at Bern",
               lambda: (t2m.sel(valid_time="2022").sel(**BERN, method="nearest").load() - 273.15))
    save(da.rename(valid_time="time"), path, "ERA5 via Icechunk (Earthmover, AWS), Copernicus/ECMWF")


def icechunk_ch(year, force):
    path = CACHE / f"era5_t2m_ch_{year}.nc"
    if path.exists() and not force:
        return print(f"cached {path.name}")
    t2m = icechunk_t2m("single/temporal")
    da = timed(f"Icechunk temporal: Switzerland box, hourly {year}",
               lambda: (t2m.sel(valid_time=str(year)).sel(**CH_BOX).load() - 273.15))
    save(da.rename(valid_time="time").astype("float32"), path,
         "ERA5 via Icechunk (Earthmover, AWS), Copernicus/ECMWF")


def cds_ch(year, force):
    path = CACHE / f"era5_t2m_ch_{year}_cds.nc"
    if path.exists() and not force:
        return print(f"cached {path.name}")
    try:
        import cdsapi
    except ImportError:
        sys.exit('cdsapi is not installed: run with `uv run --with "cdsapi>=0.7.7" python ...` '
                 "and set up ~/.cdsapirc (see module docstring)")
    request = {
        "product_type": ["reanalysis"], "variable": ["2m_temperature"], "year": [str(year)],
        "month": [f"{m:02d}" for m in range(1, 13)], "day": [f"{d:02d}" for d in range(1, 32)],
        "time": [f"{h:02d}:00" for h in range(24)],
        "area": [48.0, 5.5, 45.5, 10.75],   # N, W, S, E
        "data_format": "netcdf", "download_format": "unarchived",
    }
    raw = path.with_suffix(".raw.nc")
    timed("CDS: queue + download", lambda: cdsapi.Client().retrieve("reanalysis-era5-single-levels", request, str(raw)))
    with xr.open_dataset(raw) as ds:
        da = (ds["t2m"] - 273.15).load()
    save(da.rename(valid_time="time") if "valid_time" in da.dims else da, path,
         "ERA5 via Copernicus Climate Data Store, Copernicus/ECMWF")
    raw.unlink()


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--ch", type=int, metavar="YEAR", help="also fetch a Switzerland box for YEAR via Icechunk")
    p.add_argument("--cds", type=int, metavar="YEAR", help="also fetch the Switzerland box for YEAR via the CDS")
    p.add_argument("--force", action="store_true", help="re-download even if cached")
    a = p.parse_args()
    arco_bern(a.force)
    icechunk_bern(a.force)
    if a.ch:
        icechunk_ch(a.ch, a.force)
    if a.cds:
        cds_ch(a.cds, a.force)
    sys.stdout.flush()
    os._exit(0)   # gcsfs/icechunk background threads can otherwise keep the interpreter alive
