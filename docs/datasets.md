# Datasets for teaching — survey (2026-11)

Candidate data sources for the CLIM+ sessions, checked for **access without login**, **licence**, and fit
for a 75-min notebook. Session-specific data inventories:
[07: Data types](../07_Data_types/data/README.md) and
[10: Climate data formats](../10_Climate_data_formats/data/README.md).

## Used now

| Session | Data | Access | Licence |
|---|---|---|---|
| 07 time series | MeteoSwiss NBCN Bern (`ber`), daily homogenised series since 1864 (`ths200d0/dn/dx`) | direct CSV, `data.geo.admin.ch/ch.meteoschweiz.ogd-nbcn/ber/` — cached in `07_Data_types/data/meteoswiss/` | CC BY 4.0, "Source: MeteoSwiss" |
| 07 graph | small climate-litigation citation network: real case names, **fictional links** | `07_Data_types/data/synthetic/citations/citations*.json` (node-link JSON) | [CC0 1.0](../07_Data_types/data/synthetic/citations/LICENSE.md) |
| 07 images | synthetic temperature field | generated locally under `07_Data_types/data/synthetic/generated/temp_field/` (Git-ignored) | generated locally, not committed |
| 10 climate grids | synthetic daily climate data | generated locally under `10_Climate_data_formats/data/synthetic/generated/climate_data/` (Git-ignored) | generated locally, not committed |
| 10 optional | ERA5 2 m temperature via Google **ARCO-ERA5** Zarr (48 h map) | `gs://gcp-public-data-arco-era5/ar/…`, anonymous (`token="anon"`) | C3S/ECMWF source; cite and attribute when publishing results derived from ERA5 |
| 10 optional | ERA5 2 m temperature 2022, point series at Bern via **Earthmover Icechunk** (`single/temporal`) | `s3://earthmover-icechunk-era5/icechunkV2`, anonymous, needs `icechunk` + `numcodecs[pcodec]` | CC BY 4.0 (Copernicus) |

The ARCO and Icechunk notebook demos are off by default (`RUN_ERA5 = False`); `10_Climate_data_formats/scripts/fetch_era5.py`
caches subsets to `10_Climate_data_formats/data/cache/`. The optional CDS route needs an account, dataset Terms-of-Use acceptance,
an API token in `~/.cdsapirc` (Windows: `%USERPROFILE%\\.cdsapirc`) and the separately installed `cdsapi`
client. The script downloads the same small Swiss-box, 2022 2 m temperature selection as a local NetCDF
file; CDS also exposes a broader catalogue and selection options, subject to request limits and queueing.
This credentialed route is included but has not been end-to-end tested here. Setup instructions:
[CDS API](https://cds.climate.copernicus.eu/en/how-to-api).

When publishing analyses made with ERA5, cite the applicable dataset and follow its attribution guidance.
An example acknowledgement is: “The results contain modified Copernicus Climate Change Service information
[YEAR]. Neither the European Commission nor ECMWF is responsible for any use that may be made of the
Copernicus information or data it contains.” Merely describing the download route in these teaching slides
does not present ERA5 results and does not itself need this data attribution.

## Climate data

| Source | What | Access | Notes |
|---|---|---|---|
| [C2SM datasets](https://c2sm.github.io/datasets/) | CMIP, ERA5/ERA5-Land, E-OBS, CORDEX-FPSCONV, CH2011/CH2018/CH2025 | mostly ETH/CSCS filesystems (institutional account); CH2011 public download; subset requests via Zephyr | physical climate only |
| [Data@CLIM+](https://data.nccr-climplus.ch/technical) | signposts to C2SM, MeteoSwiss, CSCS Alps STAC catalogue, data requests | hub, no own data | no social-science data published (yet) |
| ERA5 – [Copernicus CDS](https://cds.climate.copernicus.eu/how-to-api) | official ERA5 | free ECMWF account + licence acceptance per dataset; `cdsapi` download only (no streaming); queued, size-limited requests | authoritative; good for "download once, cache" |
| ERA5 – [ARCO-ERA5](https://github.com/google-research/arco-era5) (Google Cloud) | analysis-ready Zarr, 0.25°, hourly 1940– | anonymous | chunks `time: 1` → maps fast, point series slow (used to teach chunking) |
| ERA5 – [Earthmover Icechunk](https://registry.opendata.aws/earthmover-era5) (AWS) | same data stored twice: `spatial/` and `temporal/` (≈1 yr × 12 × 12 tiles) | anonymous S3, needs `icechunk` | CC BY 4.0; ideal contrast/fix for the ARCO chunking problem |
| ERA5 – NCAR `s3://nsf-ncar-era5` | monthly NetCDF files | anonymous S3 | file-per-month, less turnkey |
| [MeteoSwiss open data](https://opendatadocs.meteoswiss.ch/) | NBCN (`ogd-nbcn`, homogenised, `ths*`) and SwissMetNet (`ogd-smn`, `tre*`) | STAC + direct CSV | CC BY 4.0; don't mix the parameter families |

## Policy, law and social science

None of the CLIM+/C2SM hubs host such data; external sources:

| Source | What | Access | Licence |
|---|---|---|---|
| [Sabin Center Climate Case Chart](https://climatecasechart.com/) | climate litigation cases, US + global | web; bulk CSV/API **only via request form** | CC BY 4.0 |
| [Climate Change Laws of the World](https://climate-laws.org/) (Grantham/LSE, Climate Policy Radar) | laws, policies, non-US litigation | web; bulk via request form | CC BY |
| [Climate Policy Radar on Hugging Face](https://huggingface.co/datasets/ClimatePolicyRadar/all-document-text-data) | full text of laws/policies/NDCs | open, no login | CC BY 4.0 |
| [Climate Policy Database](https://doi.org/10.5281/zenodo.19682932) | v2025: 6727 policies with country, sector, **decision year** | direct CSV (Zenodo), `cpdb-api`; used in `07b_policy_timeseries` via `07_Data_types/scripts/fetch_cpdb.py` | CC BY 4.0 (confirmed on Zenodo) |
| [OpenAlex](https://openalex.org/) | scholarly works + `referenced_works` → citation graph | REST API, no key (add `mailto=`) | CC0 |
| ECHR: [echr-extractor](https://github.com/maastrichtlawtech/echr-extractor) | HUDOC cases → `nodes.csv`/`edges.csv` | scraper, no auth | Apache-2.0 (tool) |
| CJEU: [cjeu_network](https://github.com/jojolindholm/cjeu_network), [Zenodo 3926736](https://zenodo.org/records/3926736) | ~22k cases, 171k citation edges (`.gml`/`.csv`) | direct download | licence not stated → cite |
| Swiss courts: [entscheidsuche.ch](https://entscheidsuche.ch/docs/) | decisions as HTML/PDF + JSON metadata | open bulk | decisions not copyrighted; citations must be parsed |

Ideas for later iterations:
- **S1 time series:** yearly counts of new climate policies (CPDB) as a real, non-physical time series.
- **S1 graph:** replace the fictional links with a real ECHR/CJEU or OpenAlex sub-network (e.g. around *KlimaSeniorinnen v. Switzerland*).

## HEALPix libraries (Windows, Python 3.14)

| Package | Status | Note |
|---|---|---|
| `healpix` (used in S2) | installs and runs in our `uv` env | `ang2pix`/`pix2ang`, `nest=True`, `lonlat=True` |
| `cdshealpix` | abi3 wheels for Windows, 3.10–3.14 | fallback if `healpix` fails on a participant laptop |
| `healpy` | no Windows wheels | don't use for the course |
| `xdggs` (+ `healpix-geo`) | pure Python / abi3 | xarray accessor for DGGS/HEALPix — worth a look for a future demo |
