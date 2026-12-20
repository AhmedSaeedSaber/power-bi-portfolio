# Alexandria air quality pipeline

[![Air quality pipeline](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/workflows/air-quality-pipeline.yml/badge.svg?branch=main)](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/workflows/air-quality-pipeline.yml)

The badge above is the latest run of this workflow on `main`. The commit that the nightly job makes for the
snapshot carries no check of its own, because a push made with the workflow token does not start another run.
That is deliberate, and the badge is the honest place to look for the state of the pipeline.

I built this to answer a question I could not answer from a dashboard: when does the air in Alexandria
actually need someone to say something, and how much of the bad air is desert dust rather than traffic.

It pulls hourly air quality and weather for Alexandria from Open-Meteo, lands it in DuckDB, models it with
dbt, tests it on every build and writes a report straight out of the models. It runs from a clone. No
account, no API key, no bill.

![Monthly and daily snapshot](screenshots/snapshot-1.png)

*Monthly mean PM2.5 and the days above the WHO 24-hour guideline. All 365 local days are in there.*

![Hourly and daily series](screenshots/snapshot-2.png)

*PM2.5 and nitrogen dioxide by local hour, and the daily PM2.5 series across the year.*

[The report as PDF](docs/air-quality-report.pdf) · [Where the data comes from](data/README.md) · [How it is built and how to talk about it](docs/walkthrough.md)

## What the year looks like

The extract covers 1 December 2025 to 30 November 2026: 8,760 hourly rows, 365 local days. These are CAMS
model values for the grid cell Alexandria sits in, not readings from a station. The average PM2.5 over the
year was 15.65 µg/m³, which is 3.1 times the WHO annual guideline of 5. Every single day averaged above
that annual number, and 120 days (32.9%) went over the 24-hour guideline of 15. Hour by hour, 2,836 of the
8,760 were over it. These figures come from the base extract committed on 19 December 2026. The nightly job
adds a rolling 30-day overlap on top of it and keeps the most recent fetch for hours that repeat, so a
rebuild after a few weeks of nightly runs can move the last decimal.

Dust is what makes the bad days bad. I count an hour as dusty when the modelled dust is at or above
50 µg/m³, and that happens for 561 hours across 41 episodes. The longest one ran 60 hours from 31 January
2026 and peaked at 438 µg/m³ of dust and 493 of PM10. Days in a dust event averaged 38.3 µg/m³ of PM2.5.
Days with no dust signal averaged 13.3. Of the 120 days over the guideline, 40 are dust days.

What is left over is the ordinary day, and it has a shape. PM2.5 averages 17.2 µg/m³ at 08:00 and 13.6 at
17:00, so the 07:00 to 09:00 window runs about 23% above late afternoon. Nitrogen dioxide peaks in the same
hour, which is the traffic signature. That gap is smaller than the seasonal one and it never goes away.

So I would run two advisory rules, not one. A dust trigger fires when dust passes 50 µg/m³ with a
south-west to west wind and a PM10 to PM2.5 ratio above 3; 84% of dust hours arrive on those three wind
sectors, which are only 28% of all hours, and the ratio in dust hours is 3.7 against 1.9 elsewhere. That
rule is a health advisory: stay indoors, move the run. The second rule is a fixed morning window, and it is
about exposure rather than dust. They should not share wording, because they are telling people different
things.

## How it runs

Two API calls per run, retried three times, each response saved gzipped next to a manifest that records the
request URL, the fetch time, the row count and a SHA-256. That is the snapshot. It means the pipeline builds
offline, gives the same answer next month, and can prove the input has not moved since.

The load into `raw.air_quality_hourly` and `raw.weather_hourly` de-duplicates on the observation timestamp
and keeps the row from the most recent fetch, so a nightly job that re-fetches the last 30 days can overlap
yesterday without corrupting anything. It prints how many duplicates it dropped.

After that it is ordinary dbt. Staging converts UTC to Africa/Cairo and trims to the window. An intermediate
model joins air quality to weather and derives the ratio, the dust flag, the wind sector and the AQI band.
Then four marts plus the hourly fact.

| Model | Grain | What I use it for |
|---|---|---|
| `fct_hourly_air_quality` | one hour | the source every other model aggregates |
| `mart_daily_air_quality` | one local day | guideline breaches, dust classification |
| `mart_hour_of_day` | one local hour | the routine peak |
| `mart_monthly_air_quality` | one month | which months carry the load |
| `mart_dust_episodes` | one dust run | duration, peak, dominant wind |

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

`report/build_report.py` reads the marts and writes an HTML page with inline SVG charts, a PDF and two PNG
snapshots. No chart library, no template engine. Every figure on the page is a query, and the captions name
the model it came from.

## Choices I made

The API returns UTC and every question I care about is in local time, so the conversion happens once, in
staging. Egypt has daylight saving, which means two days in this window are not 24 hours long: 24 April 2026
has 23, 29 October 2026 has 25. Daily averages divide by the hours actually present. My first version
converted the timestamp the wrong way and produced a duplicated hour without anything failing, which is why
there are tests about it now.

The guidelines are the WHO 2021 values: 15 µg/m³ of PM2.5 over 24 hours and 5 annual, 45 for PM10. Those
are published and I cite them. The dust threshold of 50 is mine. I picked it to separate episodes from
background, checked that what came out made sense, and left it in `dbt_project.yml` where anyone can move
it and see the effect. With station data I would fit it instead of choosing it.

A day with six or more dust hours is a dust event, one to five is dust-influenced, the rest has no dust
signal. AQI bands follow the Copernicus scale. The window defaults to the committed snapshot and a scheduled
run can move it with `AQ_WINDOW_START` and `AQ_WINDOW_END`.

## Tests

Thirty-three tests run inside `dbt build`, so a failure stops the build. Most are the usual uniqueness, null
and accepted-value checks. The ones that matter here are about time: a day must have 23, 24 or 25 hours and
nothing else, the 23-hour day must start at 01:00, the 25-hour day must repeat an hour, and the local hour
must equal UTC plus 2 or 3. The daily mart is tested against the hourly fact it aggregates, the dust episode
durations have to add up to the dust hours, and the window has to be complete.

`tools/validate.py` is the second opinion. It reads the exported CSVs, recomputes the hourly and daily
figures in plain Python without dbt, and compares them with the marts. Twelve comparisons, all matching, no
duplicate timestamps, no missing weather, no negative values. It exits non-zero if any of that changes, and
the result is in `docs/validation.json`.

The PostgreSQL scripts in `sql/` load the same CSVs into an independent database and check the same things
in a different dialect. The repository's reconciliation workflow runs them on PostgreSQL 18 with synthetic
inputs, and it passed with this project in it.

## What I checked, and what I did not

The full pipeline ran on Python 3.10 with dbt-core 1.12.8, dbt-duckdb 1.11.1 and DuckDB 1.5.6. `dbt build`
finished 41 of 41 nodes. The log is in [dbt-build.txt](docs/dbt-build.txt). I looked at the rendered PDF and
both PNGs rather than trusting that they were written.

Both workflows passed with the project included: [Air quality pipeline #2](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/runs/50530289948)
and [Reconcile portfolio data #5](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/runs/50530289985).
The nightly refresh job, the one that re-extracts 30 days and rebuilds a rolling year, is skipped on push.
It runs at 04:20 UTC and commits the refreshed extract back to `data/raw`, keeping the full-year base extract
plus the newest rolling one, so the numbers can be rebuilt from the repository alone. The first fire after I
added the cron line, on 20 December 2026, never appeared in the Actions list. The refresh run I can point at
is [Air quality pipeline #9](https://github.com/AhmedSaeedSaber/power-bi-portfolio/actions/runs/50588044165),
a manual dispatch on 20 December 2026. It finished green in 1m 28s and committed the refreshed snapshot as
`15cbd67`, which is the head of `main` and the reason the badge and the head commit tell different stories.

I have not run this on Snowflake, BigQuery or Databricks. There is no orchestrator beyond a cron line. And
nothing here has been compared with a physical monitoring station, which is the check that would tell me how
wrong the model is.

That last point is the main limit. CAMS values describe a cell about 11 km across, so the Corniche and a
residential street come out the same. Open-Meteo does not say whether the European or the global domain
answered for this coordinate, so I do not claim a resolution for the series. One location, one year, and a
threshold I chose by hand. DuckDB is a single file, which is right at 8,760 rows and wrong at 8.7 million.

## Running it

```bash
python -m venv .venv && . .venv/bin/activate     # Python 3.10+
pip install -r requirements.txt
python pipeline.py --all                          # snapshot build: load, dbt build, report, validate
python pipeline.py --all --fetch                  # re-extract the last 30 days, then build a rolling year
```

`pipeline.py` stops at the first failing step. The warehouse lands in `data/warehouse/air_quality.duckdb`,
and `dbt docs generate` works from the `transform` directory.

## CV line

Built a scheduled air-quality pipeline from a public API into a DuckDB warehouse, with dbt staging and marts, 33 automated tests including daylight-saving and reconciliation checks, and a report generated from the models.
