#!/usr/bin/env python3
"""Export the marts to CSV so they can be pasted into a Google Sheet for Looker Studio."""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parents[2]
TABLES = [
    "fct_hourly_air_quality",
    "mart_daily_air_quality",
    "mart_hour_of_day",
    "mart_monthly_air_quality",
    "mart_dust_episodes",
]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default=str(ROOT / "data/warehouse/air_quality.duckdb"))
    parser.add_argument("--out-dir", default=str(Path(__file__).resolve().parent / "csv"))
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(args.database, read_only=True)
    for table in TABLES:
        target = out_dir / f"{table}.csv"
        con.execute(f"copy (select * from analytics.{table}) to '{target}' (header, delimiter ',')")
        rows = con.execute(f"select count(*) from analytics.{table}").fetchone()[0]
        print(f"{target.name}: {rows} rows, {target.stat().st_size // 1024} KB")
    con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
