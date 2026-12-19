# Alexandria air quality pipeline

Which days and hours in Alexandria need a public-health advisory, and how much of the load is Saharan dust rather than local traffic?

A scheduled pipeline extracts hourly air-quality and weather data from the Open-Meteo API into a DuckDB warehouse, models it with dbt (staging, intermediate, marts), tests it on every build, and publishes a report generated from the marts. The whole thing runs from a clone with no account, no API key and no paid warehouse.

![Monthly and daily snapshot](screenshots/snapshot-1.png)

*Monthly mean PM2.5 and days above the WHO 24-hour guideline, all 365 local days included.*

![Hourly and daily series](screenshots/snapshot-2.png)

*Mean PM2.5 and nitrogen dioxide by local hour, and the daily mean PM2.5 series across the window.*

[Pipeline report (PDF)](docs/air-quality-report.pdf) · [Data source and retrieval](data/README.md) · [Design walkthrough](docs/walkthrough.md)

## About this data

The extract covers 1 December 2025 to 30 November 2026 in Africa/Cairo local time: 8,760 hourly rows, 365 local days, from the CAMS air-quality models and the ERA5 weather reanalysis, served by Open-Meteo. These are model values for the grid cell containing Alexandria, not readings from a monitoring station. [Retrieval, parameters and licence](data/README.md)

## Findings

- The year averaged 15.65 µg/m³ of PM2.5, 3.1 times the WHO annual guideline of 5 µg/m³. Every one of the 365 days averaged above 5.
- 120 days (32.9%) averaged above the WHO 24-hour guideline of 15 µg/m³. 2,836 of 8,760 hours (32.4%) were above it.
- Modelled dust at or above 50 µg/m³ covers 561 hours (6.4%) in 41 episodes. The longest ran 60 hours from 31 January 2026 and peaked at 438 µg/m³ of dust and 493 µg/m³ of PM10.
- Days in a dust event averaged 38.3 µg/m³ of PM2.5 against 13.3 on days with no dust signal, and dust days account for 40 of the 120 guideline days.
- The daily cycle is smaller than the seasonal one. PM2.5 averages 17.2 µg/m³ at 08:00 and 13.6 at 17:00; the 07:00–09:00 window runs 23% above 15:00–17:00, and nitrogen dioxide peaks in the same morning window.

## Recommendation

Run two advisory rules rather than one. A dust trigger, fired when modelled dust passes 50 µg/m³ with a south-west to west wind and a PM10-to-PM2.5 ratio above 3, covers the 31 dust-event days and accounts for 40 of the 120 guideline days; that rule is a health advisory for outdoor activity. A fixed 07:00–09:00 window covers the routine commute peak, which needs no dust to exceed the guideline; that rule is an exposure message. The two should not share wording, because they answer different questions.

## Pipeline

| Stage | What happens | Where |
|---|---|---|
| Extract | Two API calls per run, retried three times, each response stored gzipped with its request URL, row count and SHA-256 in a manifest | `ingest/fetch_open_meteo.py` |
| Load | Extracts are loaded into `raw.air_quality_hourly` and `raw.weather_hourly`; overlapping extracts are de-duplicated on the observation timestamp, keeping the most recently fetched row, so re-runs are idempotent | `warehouse/load_duckdb.py` |
| Stage | UTC is converted to Africa/Cairo, daylight saving included, and the analysis window is applied | `transform/models/staging` |
| Enrich | Air quality is joined to weather, dust and wind sectors and AQI bands are derived | `transform/models/intermediate` |
| Model | Four marts: hourly fact, daily, hour-of-day, monthly, plus dust episodes | `transform/models/marts` |
| Test | 33 data tests run in the same `dbt build`, including seven singular tests | `transform/models/marts/_marts.yml`, `transform/tests` |
| Report | HTML, PDF and two PNG snapshots, every figure a query against the marts | `report/build_report.py` |
| Validate | An independent Python recomputation from the CSVs is compared with the marts | `tools/validate.py` |

```text
Open-Meteo API ──► data/raw/*.json.gz + manifest.json
                          │
                          ▼
              DuckDB raw schema (idempotent load)
                          │
                          ▼
   stg_air_quality_hourly ─┐
   stg_weather_hourly ─────┴─► int_hourly_conditions ─► fct_hourly_air_quality
                                                              │
                        ┌─────────────────────────────────────┼──────────────────┐
                        ▼                     ▼               ▼                  ▼
             mart_daily_air_quality  mart_hour_of_day  mart_monthly  mart_dust_episodes
                        │
                        ▼
              report/build_report.py ─► HTML, PDF, PNG
```

## Model

| Model | Grain | Question it answers |
|---|---|---|
| `fct_hourly_air_quality` | one row per hour | What were the concentrations, the dust flag, the wind sector and the AQI band for this hour? |
| `mart_daily_air_quality` | one row per local day | Did this day breach a guideline, and was dust part of it? |
| `mart_hour_of_day` | one row per local hour | Which hours carry the routine exposure peak? |
| `mart_monthly_air_quality` | one row per month | Which months carry the load? |
| `mart_dust_episodes` | one row per contiguous dust run | How long did each episode last and how severe was it? |

## Assumptions and definitions

- **Local time.** The extract is UTC. Every model derives local time with the `Africa/Cairo` time zone, so the two daylight-saving transition days hold 23 hours (24 April 2026) and 25 hours (29 October 2026). Daily means divide by the hours actually observed. A singular test pins those two days to their expected hour ranges.
- **Guidelines.** PM2.5: 15 µg/m³ over 24 hours and 5 µg/m³ annual; PM10: 45 µg/m³ over 24 hours. These are the WHO 2021 global air-quality guideline values, applied as daily means of hourly model values.
- **Dust.** `is_dust_hour` is modelled dust at or above 50 µg/m³, a threshold recorded in `dbt_project.yml`. A day with six or more dust hours is a *dust event*, one to five a *dust-influenced* day.
- **Dust versus combustion.** The PM10-to-PM2.5 ratio separates coarse desert particles from fine combustion particles. In dust hours the ratio is 3.7 against 1.9 elsewhere, and 84% of dust hours arrive on south, south-west or west winds, which are 28% of all hours.
- **AQI bands.** The European AQI bands follow the Copernicus scale: Good ≤ 20, Fair ≤ 40, Moderate ≤ 60, Poor ≤ 80, Very poor ≤ 100, Extremely poor above 100.
- **Window.** The window is set in `dbt_project.yml` and defaults to the committed snapshot. A scheduled run can move it forward with `AQ_WINDOW_START` and `AQ_WINDOW_END`.
- **Idempotency.** Re-fetching a window that overlaps the snapshot adds rows rather than replacing them, and the load keeps the newest fetch for each hour. The duplicate count is printed on every load.

## Run it

```bash
python -m venv .venv && . .venv/bin/activate     # Python 3.10+
pip install -r requirements.txt
python pipeline.py --all                          # snapshot build: load, dbt build, report, validate
python pipeline.py --all --fetch                  # re-extract the last 30 days first, then build a rolling year
```

`pipeline.py` stops on the first failing step. The warehouse lands in `data/warehouse/air_quality.duckdb`; `dbt docs generate` and `dbt docs serve` work from the `transform` directory.

A GitHub Actions workflow runs the same build on every push and every day at 04:20 UTC, and the scheduled run re-extracts the last 30 days before rebuilding, so the report artifact always shows how the pipeline behaves on fresh data.

## Tests and validation

`dbt build` runs 41 nodes: 8 models and 33 data tests. The generic tests cover uniqueness and nulls on every key, accepted values for the hour, wind sector, AQI band and dust class, and a relationship from the hourly fact to the daily mart. The singular tests cover the failures that matter for this pipeline:

| Test | What it catches |
|---|---|
| `assert_hours_per_local_day` | a day with anything other than 23, 24 or 25 hours, which means a gap or a broken time-zone conversion |
| `assert_dst_days_are_contiguous` | a 23-hour day that does not start at 01:00, or a 25-hour day that does not repeat an hour |
| `assert_local_hour_matches_offset` | a local hour that is not UTC plus 2 or 3 |
| `assert_daily_reconciles_to_hourly` | a daily mart that disagrees with the hourly fact it should be aggregated from |
| `assert_dust_episodes_cover_every_dust_hour` | episode durations that do not add up to the dust hours in the fact |
| `assert_no_negative_or_missing_weather` | negative concentrations, or an air-quality hour without its weather row |
| `assert_window_is_complete` | a missing day inside the configured window |

`tools/validate.py` is a second opinion written without dbt: it reads the exported CSVs, recomputes the hourly and daily figures in plain Python, and compares them with the marts. [Validation results](docs/validation.json) record the comparison, and the script exits non-zero on any mismatch. The PostgreSQL scripts in `sql/` load the same CSVs into an independent database for the same checks; the repository's reconciliation workflow runs them on PostgreSQL 18 with synthetic inputs, so the SQL is exercised on every push.

## What is verified

- The full pipeline ran on Python 3.10 with dbt-core 1.12.8, dbt-duckdb 1.11.1 and DuckDB 1.5.6. `dbt build` finished with 41 of 41 nodes passing; the log is in [dbt-build.txt](docs/dbt-build.txt).
- `tools/validate.py` reported `pass`: 12 of 12 comparisons between the CSV recomputation and the marts matched, with no duplicate timestamps, no missing weather rows and no negative values.
- The report was rendered to HTML and to a five-page PDF, and both PNG snapshots were inspected for legibility.
- The PostgreSQL scripts in `sql/` were parsed with `libpg_query` (via `pglast`) and are run against PostgreSQL 18 by the repository's reconciliation workflow on every push, with synthetic inputs generated by `tools/prepare.mjs`. That workflow passed with this project included: [Reconcile portfolio data #5](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/runs/50530289985).
- The pipeline workflow passed on the same commit: [Air quality pipeline #2](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/runs/50530289948).

Not verified: the pipeline has not been run on Snowflake, BigQuery or Databricks, has no orchestrator beyond GitHub Actions cron, and does not compare the model values with a physical monitoring station.

## Limits

- CAMS values describe a grid cell of roughly 11 km, not a street. Street-level peaks, and the difference between the Corniche and a residential block, are invisible here.
- Open-Meteo serves the CAMS European domain where the location falls inside it and the global domain otherwise; the response does not say which model answered. Either way these are model values with their own error.
- One location, one year. The dust threshold and the guideline choices are analysis decisions, not measurements, and a different threshold moves the dust-day counts.
- DuckDB is a single-file warehouse: correct for this volume, and not a substitute for a multi-user warehouse with concurrency, access control and incremental models. The models rebuild in full on every run, which takes about two seconds at this size.
- GitHub Actions cron is the scheduler. It has no retries, no dependency graph and no alerting; Airflow would be the next step, and that is the honest gap in this project.

## CV line

Built a scheduled air-quality pipeline from a public API into a DuckDB warehouse with dbt staging and marts, 33 automated tests including daylight-saving and reconciliation checks, and a reproducible HTML/PDF report on top.
