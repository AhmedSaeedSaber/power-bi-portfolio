#!/usr/bin/env python3
"""Load the extracted Open-Meteo files into the raw layer of the DuckDB warehouse.

Every extract listed in data/raw/manifest.json is loaded, then de-duplicated on the
observation timestamp keeping the row from the most recently fetched file, so a
re-run of the same window or an overlapping daily extract is idempotent.
"""
from __future__ import annotations

import argparse
import gzip
import json
from pathlib import Path

import duckdb

AIR_QUALITY_COLUMNS = [
    "pm2_5",
    "pm10",
    "nitrogen_dioxide",
    "ozone",
    "sulphur_dioxide",
    "carbon_monoxide",
    "european_aqi",
    "us_aqi",
    "dust",
]
WEATHER_COLUMNS = [
    "temperature_2m",
    "relative_humidity_2m",
    "precipitation",
    "wind_speed_10m",
    "wind_direction_10m",
]
TABLE_COLUMNS = {"air_quality": AIR_QUALITY_COLUMNS, "weather": WEATHER_COLUMNS}
INTEGER_COLUMNS = {"european_aqi", "us_aqi"}


def sql_type(name: str) -> str:
    return "integer" if name in INTEGER_COLUMNS else "double"


def rows_from_extract(path: Path, variables: list[str]) -> list[tuple]:
    with gzip.open(path, "rt", encoding="utf-8") as handle:
        body = json.load(handle)
    hourly = body["hourly"]
    stamps = hourly["time"]
    series = [hourly[name] for name in variables]
    return [(stamp, *values) for stamp, *values in zip(stamps, *series)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", default="data/raw")
    parser.add_argument("--database", default="data/warehouse/air_quality.duckdb")
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    manifest = json.loads((raw_dir / "manifest.json").read_text())
    database = Path(args.database)
    database.parent.mkdir(parents=True, exist_ok=True)
    if database.exists():
        database.unlink()

    con = duckdb.connect(str(database))
    con.execute("create schema if not exists raw")
    con.execute(
        """
        create table raw.ingest_runs (
            dataset varchar,
            file varchar,
            fetched_at_utc timestamp,
            http_status integer,
            rows integer,
            first_observation_utc timestamp,
            last_observation_utc timestamp,
            sha256 varchar,
            request_url varchar
        )
        """
    )

    for dataset, variables in TABLE_COLUMNS.items():
        extracts = [item for item in manifest["extracts"] if item["dataset"] == dataset]
        if not extracts:
            raise SystemExit(f"no {dataset} extract in {raw_dir / 'manifest.json'}")

        staging = f"staging_{dataset}"
        con.execute(
            f"create table {staging} (observed_at_utc timestamp, "
            + ", ".join(f"{name} {sql_type(name)}" for name in variables)
            + ", fetched_at_utc timestamp)"
        )
        loaded = 0
        for item in extracts:
            path = raw_dir / item["file"]
            if not path.exists():
                raise SystemExit(f"manifest references a missing file: {path}")
            rows = rows_from_extract(path, variables)
            con.executemany(
                f"insert into {staging} values ({', '.join(['?'] * (len(variables) + 2))})",
                [
                    (
                        row[0],
                        *(
                            int(value) if name in INTEGER_COLUMNS and value is not None else value
                            for name, value in zip(variables, row[1:])
                        ),
                        item["fetched_at_utc"],
                    )
                    for row in rows
                ],
            )
            loaded += len(rows)
            con.execute(
                "insert into raw.ingest_runs values (?,?,?,?,?,?,?,?,?)",
                (
                    dataset,
                    item["file"],
                    item["fetched_at_utc"],
                    item["http_status"],
                    item["rows"],
                    item["first_observation_utc"],
                    item["last_observation_utc"],
                    item["sha256"],
                    item["request_url"],
                ),
            )

        target = f"raw.{dataset}_hourly"
        con.execute(
            f"""
            create table {target} as
            select {', '.join(['observed_at_utc'] + variables)}
            from (
                select *, row_number() over (
                    partition by observed_at_utc order by fetched_at_utc desc
                ) as recency
                from {staging}
            )
            where recency = 1
            order by observed_at_utc
            """
        )
        con.execute(f"drop table {staging}")
        total = con.execute(f"select count(*) from {target}").fetchone()[0]
        duplicates = loaded - total
        print(f"{target}: {total} hourly rows ({duplicates} duplicate rows dropped)")

    con.close()
    print(f"warehouse: {database}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
