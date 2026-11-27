# Climate Agent Demo

One agent, ordinary Python functions, visible tool calls. 

## Setup

Set LLM Inference Server credentials and the exact deployed tool-calling model in `.env`. Default model is `gpt-oss-120b`.

```bash
python climate_agent.py
```

## What is actually agentic?

`climate_agent.py` defines the goal and available tools. `tools.py` defines what the agent can actually do. The LLM chooses which functions to call and with which arguments; Python performs the downloads and calculations. Inspect the tool trace in the terminal. A fixed pipeline would hard-code the order; here the agent can choose a different station, year, indicator or local file based on the question.

### Exercise 1 — Gather (10–30 min)

```bash
python climate_agent.py "Discover available sources. Download daily data for Bern in 2023, inspect its columns and report the source URL and time coverage. Save a report."
```

Identify the STAC request, CSV selection and inspection in the trace. Change Bern to Lugano. The live catalogue query is scoped to an explicitly chosen station, not an unrestricted web search. Supported station codes are in `tools.py`.

### Exercise 2 — Process (30–50 min)

```bash
python climate_agent.py "Compare hot days in Bern and Lugano in 2023. Download and inspect each dataset, calculate the indicator, plot it and save a report with limitations."
```

Hot days are daily maximum temperature >= 30°C. Precipitation is the sum of provided daily totals. Mean temperature is the arithmetic mean of daily means. Missing days cause rejection, not silent interpolation. These automatic station observations are suitable for illustrating processing, not for claiming long-term climate trends. Use homogenized series for such research.

### Exercise 3 — Extend (50–65 min)

Add this function to `tools.py` and register it in the tool list in `climate_agent.py`:

```python
def count_wet_days(filename: str, year: int) -> str:
    """Count days with precipitation >= 1 mm in a complete calendar year.

    Args:
        filename: Station CSV filename from data/.
        year: Calendar year.
    """
    df = read_station(filename)
    dates = pd.date_range(f'{year}-01-01', f'{year}-12-31')
    rain = pd.to_numeric(df.set_index('date')['rre150d0'], errors='coerce').reindex(dates)
    if rain.isna().any() or (rain < 0).any():
        raise ValueError('Missing or invalid precipitation values.')
    return str(int((rain >= 1).sum()))
```

Ask the agent to compare wet days. Why could it not do this reliably before adding the tool? How would you add tests? This extension returns the value but does not add it to the plotting CSV.

### Exercise 4 — C2SM data (65–80 min)

Before class, obtain a small actual NetCDF subset from [C2SM Zephyr](https://zephyr.ethz.ch/) or an existing research dataset. For example, select an ERA5 temperature variable, a small region and a short time window if available in your account. Place the `.nc` file in `data/`. Zephyr requests are manual in this demo; there is no implemented or verified Zephyr API integration. The C2SM catalogue is linked, not scraped.

```bash
python climate_agent.py "Discover local NetCDF files. Inspect their variables, dimensions and units. Summarize one temperature variable, report missing values and explain why an unweighted sample mean is not necessarily an area-weighted climate statistic. Save a report."
```

The numerical tool deliberately does not infer units, convert Kelvin or compute spatially weighted statistics. Participants can add their own validated xarray processing function. Keep the subset under one million values per variable.

### Exercise 5 — Failure and discussion (80–90 min)

Try an unsupported station, an invalid year or an unavailable NetCDF variable. Then try this direct failure, without the LLM:

```bash
python -c "import tools; print(tools.annual_indicator('SYNTHETIC_demo.csv', 2023, 'hot_days'))"
```

Run the offline demo first to generate that file. The error explains that the requested year is missing. Discuss whether the agent should stop, choose another source, or ask the researcher for clarification. Never let it substitute a different year without disclosure.

## Troubleshooting

| Symptom | Meaning / next step |
|---|---|
| GPUStack 401 | Check API key and URL. |
| Model not found / tool call parsing failure | Check deployed model name and tool-calling support. |
| STAC 404 | Inspect the printed item URL; check station identifier/API changes. |
| No matching historical asset | Inspect STAC assets; filename conventions or coverage may differ. |
| Missing variable | Inspect CSV column names or NetCDF variable names. |
| Missing days | Do not report a complete-year indicator. Inspect coverage and source. |
| NetCDF file too large | Request smaller time/space subset. |
| Agent reaches max steps | Reduce task to one station/year/indicator. |

To isolate network retrieval from the LLM:

```bash
python -c "import tools; print(tools.download_station_year('BER', 2023))"
```

## Outputs

`data/`: cached source CSVs and manually supplied NetCDFs. `outputs/results.csv`: deterministic numerical results. `outputs/*.png`: plots. `outputs/report.md`: agent-written report; check it against numerical results and source metadata. The output directory may contain partial results after failures.

## Sources and verification

- [MeteoSwiss automatic stations](https://opendatadocs.meteoswiss.ch/a-data-groundbased/a1-automatic-weather-stations) — Source: MeteoSwiss.
- [MeteoSwiss download documentation](https://opendatadocs.meteoswiss.ch/general/download)
- [C2SM catalogue](https://c2sm.github.io/datasets/)
- [Zephyr documentation](https://c2sm.github.io/zephyr/docs/)

Offline numerical tests and Python syntax were checked during creation. Live STAC requests, GPUStack agent execution and actual C2SM data access were not verified in the creation environment. Run the individual download command and one short agent task before class. No genuine C2SM data is bundled.
