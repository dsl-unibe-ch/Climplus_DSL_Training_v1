# Data for session 10: Climate data formats

The notebook generates a synthetic daily climate dataset and runs offline by
default. No third-party dataset is committed in this session's data folder.
See the shared [dataset survey](../../docs/datasets.md) for ERA5 sources and access routes.

## Generated climate data

| File | Contents |
|---|---|
| `synthetic/generated/climate_data/s2_climate.nc` | 730 daily steps on a 40 x 60 grid; `tas` (degrees Celsius), `pr` (mm), coordinates and CF attributes |

The generation cell overwrites this file. Fresh top-to-bottom runs reset the
random seed; rerunning the generation cell alone advances the random generator.
Generated files are Git-ignored, not redistributed datasets.

Format examples and exercise outputs are written to
`synthetic/generated/climate_data/s2_formats/`. **The final cell deletes that
entire subfolder**, but not `s2_climate.nc`. Do not keep unrelated files there.
The `s2_` filenames are retained internal identifiers from the original material.

## Optional ERA5 caches

Run `../scripts/fetch_era5.py` to fetch optional ARCO, Icechunk or CDS subsets.
Downloads live in `cache/`, which is Git-ignored. Notebook online routes are off
by default; existing caches can be used without internet.

ERA5 is Copernicus Climate Change Service / ECMWF data. Cite its source and
follow the current attribution terms when publishing derived analyses. These
ignored caches were not part of the committed-dataset redistribution check.
Do not commit them merely because the source is publicly accessible.
