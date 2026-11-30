# Data for session 07: Data types

The teaching datasets listed below are small and committed, so the notebooks run **offline**.
`../scripts/fetch_data.py` documents the MeteoSwiss sources and re-downloads them (`--force`).
The CPDB source cache in `cache/` is Git-ignored. See the shared
[dataset survey](../../docs/datasets.md) for sources used by other sessions.

| File | Content | Source | Licence |
|---|---|---|---|
| `meteoswiss/ogd-nbcn_ber_d_historical.csv` | Daily homogenised temperature, Bern/Zollikofen (BER), 1864 → last full year | [MeteoSwiss Open Data, NBCN](https://opendatadocs.meteoswiss.ch/c-climate-data/c1-climate-stations) (`ch.meteoschweiz.ogd-nbcn`) | [CC BY 4.0](meteoswiss/LICENSE.md), cite "Source: MeteoSwiss" |
| `meteoswiss/ogd-nbcn_meta_parameters.csv` | Parameter codes, descriptions (de/fr/it/en), units | same | same |
| `meteoswiss/ogd-nbcn_meta_stations.csv` | Station metadata (coordinates, elevation) | same | same |
| `cpdb/cpdb_slim.csv` | Climate Policy Database v2025: 6727 policies, 10 of 28 columns (country, decision year, status, sector, instrument, objective) — optional policy notebook | NewClimate Institute, WUR, PBL, [doi:10.5281/zenodo.19682932](https://doi.org/10.5281/zenodo.19682932); re-create with `../scripts/fetch_cpdb.py` | [CC BY 4.0](cpdb/LICENSE.md) |
| `cpdb/source.json` | version, DOI, licence and creators of the CPDB file used | same | same |
| `synthetic/citations/citations.json` | 10 real climate-litigation case names with **synthetic** citation links | made up for teaching | [CC0 1.0](synthetic/citations/LICENSE.md) |
| `synthetic/citations/citations_new.json` | 3 **fictional** decisions + links (graph exercise) | made up for teaching | [CC0 1.0](synthetic/citations/LICENSE.md) |

## Redistribution on GitHub

The committed datasets above may be redistributed publicly. The MeteoSwiss
[official terms](https://opendatadocs.meteoswiss.ch/general/terms-of-use) and the
CPDB [specific Zenodo release](https://zenodo.org/records/19682932) were checked
on **2026-11-27**: both permit redistribution under CC BY 4.0. The cached CPDB
source checksum matches that release, and the committed subset was checked
against it. Keep the accompanying licence notices, attribution, source links
and modification statements when copying these datasets.

Committed citation datasets and their licence live in `synthetic/citations/`,
separate from notebook-generated climate fields in `synthetic/generated/`.
The synthetic JSON files retain their existing CC0 dedication. No single licence
is applied to every file under `data/`; consult each dataset's linked notice.
Ignored caches are **not** included in this redistribution check
and must not be committed. Public access alone is not a redistribution licence.
Before refreshing a dataset or replacing synthetic citations with real extracts,
check the new source's terms and update the corresponding notice and provenance.

## Generated synthetic climate fields

The notebooks write reproducible teaching fields to `synthetic/generated/`, which
is Git-ignored and not shared with the committed datasets. These files are
overwritten whenever their generation cells run:

| File | Notebook | Contents |
|---|---|---|
| `synthetic/generated/temp_field/s1_temperature_field.npz` | `07_data_types.ipynb` | NumPy arrays `temperature` (°C, shape 50 × 80), `lat` (°N) and `lon` (°E) |

Fresh top-to-bottom notebook runs reset the random seeds; rerunning a generation
cell alone advances the random generator and can produce different values.
Session 10 has its own [climate dataset folder](../../10_Climate_data_formats/data/README.md).

## MeteoSwiss NBCN file format

- Separator `;`, encoding ASCII/UTF-8, one row per day.
- `reference_timestamp` like `01.01.1864 00:00` → `pd.to_datetime(..., format="%d.%m.%Y %H:%M")`.
- Columns used in S1 (all °C, 2 m above ground):

| Code | Meaning |
|---|---|
| `ths200d0` | daily mean temperature, homogenised |
| `ths200dn` | daily minimum temperature, homogenised |
| `ths200dx` | daily maximum temperature, homogenised |
| `th9120dv`, `th91dndv`, `th91dxdv` | deviation of mean / min / max from the 1991–2020 norm |

"Homogenised" = corrected for non-climatic jumps (station moves, instrument changes), so the long series is
comparable over time. The min/max series still contain gaps (e.g. 1871) — a realistic lesson in reporting coverage.

## Citation JSON format

NetworkX *node-link* format: readable with plain `json.load` **and** with `nx.node_link_graph(data, edges="links")`.

```json
{"directed": true, "multigraph": false, "graph": {"edge_meaning": "source cites target"},
 "nodes": [{"id": "Urgenda", "year": 2019, "level": "national", "country": "NL"}],
 "links": [{"source": "Neubauer", "target": "Urgenda"}]}
```

To swap in real citations (e.g. extracted with TextLab), keep `id` unique and the `source → target` meaning;
extra attributes are fine. See the [shared survey](../../docs/datasets.md) for open sources of real citation and litigation data.
