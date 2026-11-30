# Write your own LLM agent for climate data (advanced)
**Estimated Time** : 60 minutes, hands-on. 
You build a simple agent from scratch, give it tools for open climate data, add your own data tool, and then see the same agent in [smolagents](https://huggingface.co/docs/smolagents).

Start with the notebook: **`LLM Agents for Climate Data.ipynb`**.

| File | What it is |
|---|---|
| `LLM Agents for Climate Data.ipynb` | The session, step by step |
| `tools.py` | Core tools: `geocode`, `get_daily_weather` (ERA5), `count_days_above`, `yearly_statistic`, plus helpers for writing your own |
| `agent.py` | The whole agent: tool descriptions from docstrings + the loop (~60 lines). Also usable from the terminal |
| `solutions.py` | More tools (solutions for Exercise 1): MeteoSwiss stations, CO₂, GISTEMP |
| `offline.py` | Makes the tools read `offline_data/` instead of calling the APIs. No need to read it |
| `offline_data/` | Pre-downloaded data the tools read by default (no API calls during the session) |
| `download_offline_data.py` | Instructor script: refreshes `offline_data/` (needs internet) |

## Setup

Use the shared environment from the repository root (see the main README). The agent reads `INFERENCE_SERVER_URL` and `INFERENCE_SERVER_API_KEY` from `.env` in the repository root. The model defaults to `gpt-oss-120b`; to use another tool-calling model, set `AGENT_MODEL` in `.env`.

From the terminal:

```bash
cd 08_LLM_Data_Processing/advanced
python agent.py "How many hot days did Bern have each year from 2015 to 2024?"
```

## Data sources

Data Sources are open and do not need an account or API key for this exercise. The tools work **offline by default**, they read pre-downloaded copies from `offline_data/` (committed to the repo): ERA5 1991–2025 for Bern, Geneva, Lugano, Zurich and Jungfraujoch, place coordinates, five MeteoSwiss stations, CO₂, GISTEMP. This is done as Open-Meteo imposes API rate-limiting and may prevent live demo for excessive requests. 

Requests outside that coverage return an error unless you set `offline.ONLINE = True` to download live. Tables the tools produce are saved in `data/`.

| Source | Used for | 
|---|---|
| [Open-Meteo Historical Weather](https://open-meteo.com/en/docs/historical-weather-api) | ERA5 reanalysis, daily, 1940 to now | 
| [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api) | Place name to coordinates | 
| [MeteoSwiss open data](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations) | Station measurements | 
| [NOAA GML](https://gml.noaa.gov/ccgg/trends/) | Mauna Loa CO₂ | 
| [NASA GISTEMP v4](https://data.giss.nasa.gov/gistemp/) | Global temperature anomaly | 

[C2SM datasets](https://c2sm.github.io/datasets/), require access. If you have it, wrap your data in a tool (see the take-home part of the notebook). 

[OpenAlex](https://openalex.org/) (literature search) now needs a free API key for more than a few requests per network, so it is a good take-home tool to add yourself.

[PANGAEA](https://www.pangaea.de/) (open archive of published Earth and environmental science datasets) has a search API without login: another take-home idea, a tool that *finds* datasets instead of fetching a known one.

<details>
<summary><b>Datasets and variables: what each column means</b> (click to expand)</summary>

#### ERA5 reanalysis: `get_daily_weather`

Daily values for one ~25 km grid cell, not a station. Offline copies: 1991–2025 for Bern, Geneva, Lugano, Zurich and Jungfraujoch (`offline_data/era5_*.csv`). The grid cell's coordinates and elevation are in the tool's summary.

| Variable | Unit | Meaning | Offline? |
|---|---|---|---|
| `date` | YYYY-MM-DD | Day (local time) | yes |
| `temperature_2m_max` | °C | Daily maximum air temperature 2 m above ground | yes |
| `temperature_2m_min` | °C | Daily minimum air temperature 2 m above ground | yes |
| `temperature_2m_mean` | °C | Daily mean air temperature 2 m above ground | yes |
| `precipitation_sum` | mm | Total precipitation (rain + snow as water) over the day | yes |
| `snowfall_sum` | cm | Total snowfall over the day | online only |
| `wind_speed_10m_max` | km/h | Maximum wind speed 10 m above ground | online only |
| `sunshine_duration` | s | Seconds of sunshine in the day | online only |
| `et0_fao_evapotranspiration` | mm | Reference evapotranspiration (FAO-56 Penman-Monteith) | online only |

"Online only" variables need `offline.ONLINE = True`.

#### MeteoSwiss stations: `get_meteoswiss_station`

Daily measurements at one weather station (SwissMetNet). Offline copies from 1991 for BER (Bern/Zollikofen), GVE (Genève/Cointrin), LUG (Lugano), SMA (Zürich/Fluntern) and JUN (Jungfraujoch). The tool renames the columns to the ERA5 names so you can compare station and reanalysis.

| Raw column | Renamed to | Unit | Meaning |
|---|---|---|---|
| `station_abbr` | – | – | Station code |
| `reference_timestamp` | `date` | DD.MM.YYYY HH:MM | Day of the measurement |
| `tre200dx` | `temperature_2m_max` | °C | Daily maximum air temperature 2 m above ground |
| `tre200dn` | `temperature_2m_min` | °C | Daily minimum air temperature 2 m above ground |
| `tre200d0` | `temperature_2m_mean` | °C | Daily mean air temperature 2 m above ground |
| `rre150d0` | `precipitation_sum` | mm | Daily precipitation total, 06 UTC to 06 UTC the next day |

Empty values are missing measurements (Jungfraujoch, for example, has no precipitation series).

#### Global context: `get_co2_record`, `get_global_temperature_anomaly`

| File | Column | Unit | Meaning |
|---|---|---|---|
| `co2_mauna_loa.csv` | `year` | – | Year (from 1959) |
| | `mean` | ppm | Annual mean CO₂ concentration at Mauna Loa, Hawaii |
| | `unc` | ppm | Uncertainty of the annual mean |
| `gistemp_global.csv` | `Year` | – | Year (from 1880) |
| | `J-D` | °C | Global mean surface temperature anomaly, January–December, relative to 1951–1980 |

#### Places: `geocode`

`offline_data/geocode.json` holds Bern, Geneva, Lugano, Zurich, Jungfraujoch, Basel, Davos and Sion: `name`, `country`, `admin1` (canton), `latitude`, `longitude` (decimal degrees) and `elevation` (m). Only the first five have ERA5 data offline.

</details>


## Troubleshooting

| Symptom | Meaning / next step |
|---|---|
| `403` / `401` from the inference server | Not on the university network or VPN, or wrong API key |
| Model answers without calling tools | Model or server has no tool-calling support; try another model via `AGENT_MODEL` |
| `ERROR: ...` in the trace | A tool failed; the error text goes back to the model. That is intended: read it |
| `Stopped after 12 steps` | Question too broad: split it, or raise `max_steps` |
| `400` from Open-Meteo | Date outside the available range (ERA5: 1940 to a few days ago) |
