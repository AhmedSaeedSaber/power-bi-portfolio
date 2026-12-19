# Data source and retrieval

## What this is

Hourly air-quality and weather values for Alexandria, Egypt (31.2001 N, 29.9187 E), from the
Open-Meteo API. The values come from the Copernicus Atmosphere Monitoring Service (CAMS) air-quality
models and the ERA5 weather reanalysis. They are model output for the grid cell containing the
requested coordinates, not measurements from a monitoring station.

## Requests

Both extracts were made with `ingest/fetch_open_meteo.py`, which stores the exact request URL in
`manifest.json`. The parameters that matter:

| Parameter | Air quality | Weather |
|---|---|---|
| Endpoint | `air-quality-api.open-meteo.com/v1/air-quality` | `archive-api.open-meteo.com/v1/archive` |
| `start_date` / `end_date` | 2025-11-30 / 2026-11-30 | 2025-11-30 / 2026-11-30 |
| `timezone` | `UTC` | `UTC` |
| Hourly variables | `pm2_5`, `pm10`, `nitrogen_dioxide`, `ozone`, `sulphur_dioxide`, `carbon_monoxide`, `european_aqi`, `us_aqi`, `dust` | `temperature_2m`, `relative_humidity_2m`, `precipitation`, `wind_speed_10m`, `wind_direction_10m` |

The extract starts one day before the analysis window so that the first local day (1 December 2025)
is complete in Africa/Cairo time. The staging models trim to the window, which leaves 8,760 hours
across 365 local days.

The API returned 8,784 hourly rows per dataset, with no missing values. The requested point resolves
to 31.2 N, 29.9 E at 12 m elevation in the response.

## Files

| File | Contents |
|---|---|
| `raw/air_quality_2025-11-30_2026-11-30.json.gz` | the air-quality response as received, gzipped |
| `raw/weather_2025-11-30_2026-11-30.json.gz` | the weather response as received, gzipped |
| `raw/manifest.json` | one entry per extract: request URL, fetch time, HTTP status, row count, first and last observation, SHA-256 of the uncompressed payload |
| `raw/*.csv` | exported from the raw tables for the PostgreSQL checks; not committed |

The extracts are committed so the pipeline builds from a clone without calling the API.
`tools/validate.py` re-hashes every extract against the manifest, so a corrupted or edited snapshot
fails validation.

## Model resolution and what it means

Open-Meteo documents its air-quality data as the 11 km CAMS European forecast and reanalysis plus
the 45 km CAMS global composition forecasts, and states that the two domains are not coupled. The
response does not say which domain answered for a given coordinate, so this repository does not
claim a resolution for the Alexandria series. Either way the value describes a grid cell, and
street-level variation inside the city is not represented.

## Licence and attribution

Open-Meteo API data are offered under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The
free API is for non-commercial use, limited to 10,000 calls a day and 5,000 an hour; this pipeline
makes two calls per run.

- Air-quality data by [Open-Meteo.com](https://open-meteo.com/), derived from Copernicus CAMS.
- Weather data by [Open-Meteo.com](https://open-meteo.com/), derived from ERA5 (Copernicus C3S/ECMWF).
- [Open-Meteo licence](https://open-meteo.com/en/license) · [Terms of use](https://open-meteo.com/en/terms)

WHO guideline values are from the [WHO global air quality guidelines (2021)](https://www.who.int/publications/i/item/9789240034228)
as summarised in the [WHO ambient air quality fact sheet](https://www.who.int/news-room/fact-sheets/detail/ambient-(outdoor)-air-quality-and-health):
PM2.5 5 µg/m³ annual and 15 µg/m³ over 24 hours; PM10 45 µg/m³ over 24 hours.
