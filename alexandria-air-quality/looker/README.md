# Looker project

LookML for the air-quality marts. It cannot run from here. Looker project files only do anything inside a
Looker instance, pointed at a database connection, so this folder is source code waiting for somewhere to
run.

There is a second limit that matters more. Looker has no DuckDB dialect, and DuckDB is where the pipeline
writes. To use this you would copy the five mart tables into a database Looker does speak, PostgreSQL or
Snowflake or BigQuery, under an `analytics` schema, and then change the `connection:` line in
`alexandria_air_quality.model.lkml` from `portfolio_warehouse` to whatever your connection is called. The
table and column names are already right; the `sql/` folder in this project shows how the tables are built
and the dbt models show what is in them.

## What is in here

`alexandria_air_quality.model.lkml` holds the connection, the include and five explores, one per mart.
`views/` holds one view per mart, each pointing at its table with `sql_table_name`.

| View | Grain | The question it answers |
|---|---|---|
| `fct_hourly_air_quality` | one hour | what the air did in a given hour, and whether that hour was dusty |
| `mart_daily_air_quality` | one local day | did the day breach a guideline, and was dust part of it |
| `mart_hour_of_day` | one local hour, 24 rows | the shape of a normal day |
| `mart_monthly_air_quality` | one month | the seasonal picture |
| `mart_dust_episodes` | one dust run | how long an episode lasted and how bad it got |

## The measures that carry the argument

These are the ones I would put on a dashboard, with what they return on the committed window so you can
check a connection is wired up properly.

| Measure | View | Committed window |
|---|---|---|
| `pm2_5_mean` | `fct_hourly_air_quality` | 15.65 µg/m³, against a WHO annual guideline of 5 |
| `hours_over_pm25_guideline` | `fct_hourly_air_quality` | 2,836 of 8,760 hours |
| `dust_hours` | `fct_hourly_air_quality` | 561, which is 6.4% of the year |
| `days_over_pm25_guideline` | `mart_daily_air_quality` | 120 of 365 days |
| `share_days_over_pm25_guideline` | `mart_daily_air_quality` | 32.9% |
| `worst_day_pm2_5` | `mart_daily_air_quality` | 78.1 µg/m³ on 7 January 2026 |
| `dust_days` | `mart_daily_air_quality` | 45 |
| `episodes` | `mart_dust_episodes` | 41 |
| `longest_episode` | `mart_dust_episodes` | 60 hours, starting 31 January 2026 |
| `pm2_5_mean` | `mart_hour_of_day` | 17.2 µg/m³ at 08:00 against 13.6 at 17:00 |

Two of the measures are deliberately not the same thing as their neighbours. The daily view's
`mean_of_daily_pm2_5` averages daily averages, so it can drift a little from the hourly mean on the two
daylight-saving days, which are 23 and 25 hours long. And `hours_over_pm25_guideline` applies a 24-hour
guideline to single hours, which is a flag for finding where the bad hours sit, not a health verdict on that
hour.

## If you have an instance

Create a project, drop these files in, set the connection, then hit Validate. I have not done that. The
LookML here has been checked for balanced braces, terminated `sql:` statements and column names that exist in
the marts, and nothing more. Until it is opened in a Looker instance and validated, treat it as unverified
code, which is exactly what it is.

For the same numbers in a tool that runs without an account, use the report in `../report/` or the PDF in
`../docs/`. For Looker Studio there is a build note and exported CSVs in `studio/`.
