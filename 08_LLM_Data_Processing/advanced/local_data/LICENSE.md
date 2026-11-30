# Pre-downloaded data: licences and attribution

This notice covers the data files in this folder. They are copies of open data, downloaded with
`../download_local_data.py` so that the session does not depend on live API calls. It does **not**
cover the repository code, notebooks or slides.

Downloaded on **2026-11-30**. The linked licences and terms govern; this notice summarises them.

## Place coordinates (CC BY 4.0)

SPDX-License-Identifier: CC-BY-4.0

File: `geocode.json`

> Place data from [GeoNames](https://www.geonames.org/) (CC BY 4.0), retrieved via the
> [Open-Meteo.com](https://open-meteo.com/) geocoding API (CC BY 4.0).

Changes: only the first search result per place, with name, country, region, coordinates and elevation.

## ERA5 reanalysis (Copernicus licence, via Open-Meteo CC BY 4.0)

Files: `era5_*.csv` (daily ERA5, 1991–2025, for Bern, Geneva, Lugano, Zurich, Jungfraujoch), `meta.json`
(units and grid cell of each file)

> Contains modified Copernicus Climate Change Service information 2026. Neither the European
> Commission nor ECMWF is responsible for any use that may be made of the Copernicus information
> or data it contains.
>
> Weather data by [Open-Meteo.com](https://open-meteo.com/) (CC BY 4.0). Zippenfenig, P. (2023).
> Open-Meteo.com Weather API [Computer software]. Zenodo. https://doi.org/10.5281/ZENODO.7970649

Licences: [Licence to use Copernicus Products](https://cds.climate.copernicus.eu/licences/licence-to-use-copernicus-products)
(free, worldwide; redistribution and modification allowed with the notice above, clauses 4 and 5);
[Open-Meteo licence](https://open-meteo.com/en/licence) (CC BY 4.0; free API for non-commercial use,
which includes educational use).

Changes: daily values for one grid cell per place, as returned by the Open-Meteo archive API
(`models=era5`), saved as CSV.

## MeteoSwiss Open Data (CC BY 4.0)

SPDX-License-Identifier: CC-BY-4.0

Files: `ogd-smn_*_d_historical.csv` (SwissMetNet daily data for BER, GVE, LUG, SMA, JUN)

> Source: MeteoSwiss

Licence: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/);
[MeteoSwiss terms of use](https://opendatadocs.meteoswiss.ch/general/terms-of-use).
Original files: `https://data.geo.admin.ch/ch.meteoschweiz.ogd-smn/<station>/ogd-smn_<station>_d_historical.csv`.

Changes: cut to the columns `station_abbr`, `reference_timestamp`, `tre200dx`, `tre200dn`,
`tre200d0`, `rre150d0` and to the period from 1991-01-01. MeteoSwiss does not endorse this
repository and gives no guarantee of correctness or completeness.

## PANGAEA dataset (CC BY 4.0)

SPDX-License-Identifier: CC-BY-4.0

File: `pangaea_930153.csv`

> Fischer, A; Markl, G; Kuhn, M: Glacier mass balance Ochsentaler Glacier 1990 to 1998.
> PANGAEA, https://doi.org/10.1594/PANGAEA.930153

Changes: data table only, without the metadata header.

## US government data (public domain, citation requested)

| File | Source | Please cite |
|---|---|---|
| `co2_mauna_loa.csv` | NOAA Global Monitoring Laboratory, [annual mean CO₂ at Mauna Loa](https://gml.noaa.gov/ccgg/trends/) | Lan, X., Tans, P. and K.W. Thoning: Trends in globally-averaged CO₂ determined from NOAA Global Monitoring Laboratory measurements. https://doi.org/10.15138/9N0H-ZH07 |
| `gistemp_global.csv` | NASA GISS, [GISTEMP v4](https://data.giss.nasa.gov/gistemp/) | GISTEMP Team, 2026: GISS Surface Temperature Analysis (GISTEMP), version 4. NASA Goddard Institute for Space Studies. Lenssen, N., et al., 2019: Improvements in the GISTEMP uncertainty model. J. Geophys. Res. Atmos., 124, 6307–6326, https://doi.org/10.1029/2018JD029522 |

Changes: `gistemp_global.csv` keeps only the columns `Year` and `J-D`; the CO₂ file is the CSV
without its comment header.
