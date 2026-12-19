#!/usr/bin/env python3
"""Export the raw layer to CSV so the PostgreSQL scripts can check the same rows."""
from __future__ import annotations

import argparse
from pathlib import Path

import duckdb


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default="data/warehouse/air_quality.duckdb")
    parser.add_argument("--out-dir", default="data/raw")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(args.database, read_only=True)
    for table in ("air_quality_hourly", "weather_hourly"):
        target = out_dir / f"{table}.csv"
        con.execute(
            f"copy (select * from raw.{table} order by observed_at_utc) "
            f"to '{target}' (header, delimiter ',')"
        )
        rows = con.execute(f"select count(*) from raw.{table}").fetchone()[0]
        print(f"{target}: {rows} rows")
    con.close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
