# Write your own LLM agent for climate data (advanced)

60 minutes, hands-on. You build an agent from scratch (a plain Python loop, no framework), give it tools for open climate data, add your own data tool, and then see the same agent in [smolagents](https://huggingface.co/docs/smolagents).

Start with the notebook: **`LLM Agents for Climate Data.ipynb`**.

| File | What it is |
|---|---|
| `LLM Agents for Climate Data.ipynb` | The session, step by step |
| `tools.py` | Core tools: `geocode`, `get_daily_weather` (ERA5), `count_days_above`, `yearly_statistic`, plus helpers for writing your own |
| `agent.py` | The whole agent: tool descriptions from docstrings + the loop (~60 lines). Also usable from the terminal |
| `solutions.py` | More tools (solutions for Exercise 1): CMIP6 projections, MeteoSwiss stations, CO₂, GISTEMP, GloFAS river discharge, PANGAEA search and download |
| `local_data/` | Pre-downloaded data the tools read by default (no API calls during the session) |
| `download_local_data.py` | Instructor script: refreshes `local_data/` (needs internet) |

## Setup

Use the shared environment from the repository root (see the main README). The agent reads `INFERENCE_SERVER_URL` and `INFERENCE_SERVER_API_KEY` from `.env` in the repository root. The model defaults to `gpt-oss-120b`; to use another tool-calling model, set `AGENT_MODEL` in `.env`.

From the terminal:

```bash
cd 08_LLM_Data_Processing/advanced
python agent.py "How many hot days did Bern have each year from 2015 to 2024?"
```

## Data sources

All open: no account or API key needed. The tools work **offline by default**: they read pre-downloaded copies from `local_data/` (committed to the repo: ERA5 1991–2025 for Bern, Geneva, Lugano, Zurich and Jungfraujoch, CMIP6 and GloFAS for Bern, five MeteoSwiss stations, CO₂, GISTEMP, one PANGAEA dataset). Requests outside that coverage return an error unless you set `tools.ONLINE = True` to download live. Tables the tools produce are saved in `data/`.

| Source | Used for | Licence / notes |
|---|---|---|
| [Open-Meteo Historical Weather](https://open-meteo.com/en/docs/historical-weather-api) | ERA5 reanalysis, daily, 1940 to now | CC BY 4.0, non-commercial use free; ~25 km grid cells |
| [Open-Meteo Climate](https://open-meteo.com/en/docs/climate-api) | CMIP6 HighResMIP projections, 1950–2050 | CC BY 4.0 |
| [Open-Meteo Flood](https://open-meteo.com/en/docs/flood-api) | GloFAS river discharge | CC BY 4.0 |
| [Open-Meteo Geocoding](https://open-meteo.com/en/docs/geocoding-api) | Place name to coordinates | CC BY 4.0 |
| [MeteoSwiss open data](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations) | Station measurements | Source: MeteoSwiss; raw observations, not homogenized |
| [NOAA GML](https://gml.noaa.gov/ccgg/trends/) | Mauna Loa CO₂ | Public domain |
| [NASA GISTEMP v4](https://data.giss.nasa.gov/gistemp/) | Global temperature anomaly | Public domain |
| [PANGAEA](https://www.pangaea.de/) | Search and download published datasets | Per dataset; most CC BY, some need a login |

Open-Meteo limits requests per IP address, and a classroom shares one IP: a few multi-decade requests are enough to hit the limit. That is why live downloads are off by default. Instructors: refresh `local_data/` before the course with `uv run python download_local_data.py` (delete `local_data/` first to re-download everything).

Not used: [C2SM datasets](https://c2sm.github.io/datasets/) need institutional access. If you have it, wrap your data in a tool (see the take-home part of the notebook). [OpenAlex](https://openalex.org/) (literature search) now needs a free API key for more than a few requests per network, so it is a good take-home tool to add yourself.

## Before teaching

1. Run the setup cell (connection test) from the university network or VPN.
2. Run Part 3 and the Exercise 1 solution cell once; if `gpt-oss-120b` does not produce tool calls, check that tool calling is enabled for the model on the inference server.

## Troubleshooting

| Symptom | Meaning / next step |
|---|---|
| `403` / `401` from the inference server | Not on the university network or VPN, or wrong API key |
| Model answers without calling tools | Model or server has no tool-calling support; try another model via `AGENT_MODEL` |
| `ERROR: ...` in the trace | A tool failed; the error text goes back to the model. That is intended: read it |
| `Stopped after 12 steps` | Question too broad: split it, or raise `max_steps` |
| `400` from Open-Meteo | Date outside the available range (ERA5: 1940 to a few days ago; projections: 1950–2050) |
