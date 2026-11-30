# 06 · NumPy and pandas

Day 2, beginner track, 10:45–12:00.

Open `numpy_pandas.ipynb` in VS Code and pick the repository's `.venv` as the kernel (top
right). Follow the [shared environment setup](../README.md#local-environment-setup) if needed.

| file | what |
|---|---|
| `numpy_pandas.ipynb` | the notebook: a first table, six agent bugs and their checks, NumPy on a grid |
| `data/abstracts/` | 40 research abstracts in four topic folders (and a few surprises) |
| `data/abstracts_sources.csv` | authors, title, DOI and licence of every abstract |
| `data/GlobalLandTemperaturesByCountry.csv` | the Berkeley Earth country file from Day 1 |
| `data/berkeley_europe_1deg_1950-2024.npz` | Europe, 1° grid, monthly 1950–2024 (see below) |

## Data

| file | source | licence |
|---|---|---|
| `abstracts/` | [OpenAlex](https://openalex.org); articles published under CC BY 4.0, credited in `abstracts_sources.csv` | CC BY 4.0 |
| `GlobalLandTemperaturesByCountry.csv` | Berkeley Earth via Kaggle, identical to `01_Workflow_Git_AI/data/` | CC BY-NC-SA 4.0 |
| `berkeley_europe_1deg_1950-2024.npz` | cut from Berkeley Earth `Land_and_Ocean_LatLong1.nc` ([berkeleyearth.org/data](https://berkeleyearth.org/data/)) | CC BY-NC 4.0 |

The `.npz` holds seven arrays:

| array | shape | what |
|---|---|---|
| `anomaly` | (900, 36, 70) | °C, difference from the 1951–1980 average; months × latitudes × longitudes |
| `climatology` | (12, 36, 70) | °C, absolute mean temperature of each month, 1951–1980 |
| `land_mask` | (36, 70) | 0 = sea, 1 = land |
| `lat`, `lon` | (36,), (70,) | cell centres: 35.5–70.5 °N, 24.5 °W–44.5 °E |
| `year`, `month` | (900,) | the date of each step of the time axis |
