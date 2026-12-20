#!/usr/bin/env python3
"""Run the Alexandria air-quality pipeline end to end.

    python pipeline.py --all              # rebuild from the committed extract snapshot
    python pipeline.py --all --fetch      # re-extract the rolling window from Open-Meteo first

Steps: extract (optional) -> load raw layer -> export CSVs -> dbt build (models + tests)
-> build the HTML/PDF report -> independent validation. Any failing step stops the run
with a non-zero exit code.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
from datetime import date, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SNAPSHOT_START = "2025-12-01"
SNAPSHOT_END = "2026-11-30"


def run(command: list[str], **kwargs) -> None:
    print("$", " ".join(command), flush=True)
    subprocess.run(command, check=True, cwd=ROOT, **kwargs)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--all", action="store_true", help="run every step")
    parser.add_argument("--fetch", action="store_true", help="re-extract before loading")
    parser.add_argument("--window-days", type=int, default=30, help="days to re-extract")
    args = parser.parse_args()

    if not args.all:
        parser.print_help()
        return 2

    python = sys.executable
    environment = os.environ.copy()
    environment["DBT_DUCKDB_PATH"] = str(ROOT / "data/warehouse/air_quality.duckdb")
    if args.fetch:
        start = (date.today() - timedelta(days=args.window_days)).isoformat()
        end = date.today().isoformat()
        run([python, "ingest/fetch_open_meteo.py", "--start", start, "--end", end])
        environment.setdefault("AQ_WINDOW_START", (date.today() - timedelta(days=365)).isoformat())
        environment.setdefault("AQ_WINDOW_END", (date.today() - timedelta(days=1)).isoformat())
    run([python, "warehouse/load_duckdb.py"])
    run([python, "warehouse/export_csv.py"])
    run(
        ["dbt", "build", "--profiles-dir", "transform", "--project-dir", "transform"],
        env=environment,
    )
    run([python, "report/build_report.py"])
    run([python, "tools/validate.py"], env=environment)
    print("pipeline complete", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
