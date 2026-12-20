#!/usr/bin/env python3
"""Independent checks of the pipeline, written without dbt.

Reads the committed extracts and the exported CSVs, recomputes the headline numbers in
plain Python, and compares them with the dbt marts. Writes docs/validation.json and exits
non-zero on any mismatch, so the same script can gate a release.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import json
import os
from collections import defaultdict
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo

import duckdb

ROOT = Path(__file__).resolve().parent.parent
LOCAL = ZoneInfo("Africa/Cairo")
# Same window the dbt models build, so a rolling refresh compares like with like.
WINDOW_START = date.fromisoformat(os.environ.get("AQ_WINDOW_START", "2025-12-01"))
WINDOW_END = date.fromisoformat(os.environ.get("AQ_WINDOW_END", "2026-11-30"))
PM25_GUIDELINE = 15
PM10_GUIDELINE = 45
DUST_THRESHOLD = 50


def read_manifest(raw_dir: Path) -> dict:
    return json.loads((raw_dir / "manifest.json").read_text())


def check_extracts(raw_dir: Path, manifest: dict) -> dict:
    results = []
    for item in manifest["extracts"]:
        path = raw_dir / item["file"]
        with gzip.open(path, "rb") as handle:
            payload = handle.read()
        digest = hashlib.sha256(payload).hexdigest()
        body = json.loads(payload)
        rows = len(body["hourly"]["time"])
        results.append(
            {
                "file": item["file"],
                "rows_in_file": rows,
                "rows_in_manifest": item["rows"],
                "sha256_matches": digest == item["sha256"],
                "rows_match": rows == item["rows"],
            }
        )
    return {"checks": results, "passed": all(r["sha256_matches"] and r["rows_match"] for r in results)}


def read_csv(path: Path) -> list[dict]:
    with path.open(newline="", encoding="utf-8") as handle:
        return list(csv.DictReader(handle))


def to_local(stamp: str) -> datetime:
    return datetime.strptime(stamp, "%Y-%m-%d %H:%M:%S").replace(tzinfo=timezone.utc).astimezone(LOCAL)


def recompute(raw_dir: Path) -> dict:
    air = read_csv(raw_dir / "air_quality_hourly.csv")
    weather = read_csv(raw_dir / "weather_hourly.csv")
    weather_keys = {row["observed_at_utc"] for row in weather}

    rows = []
    duplicates = 0
    seen = set()
    for row in air:
        if row["observed_at_utc"] in seen:
            duplicates += 1
            continue
        seen.add(row["observed_at_utc"])
        local = to_local(row["observed_at_utc"])
        rows.append(
            {
                "local": local,
                "local_date": local.date(),
                "pm25": float(row["pm2_5"]),
                "pm10": float(row["pm10"]),
                "dust": float(row["dust"]),
                "has_weather": row["observed_at_utc"] in weather_keys,
            }
        )

    rows = [row for row in rows if WINDOW_START <= row["local_date"] <= WINDOW_END]
    by_day = defaultdict(list)
    for row in rows:
        by_day[row["local_date"]].append(row)

    daily = {
        day: {
            "hours": len(items),
            "pm25_mean": sum(item["pm25"] for item in items) / len(items),
            "pm10_mean": sum(item["pm10"] for item in items) / len(items),
            "dust_hours": sum(1 for item in items if item["dust"] >= DUST_THRESHOLD),
        }
        for day, items in by_day.items()
    }

    ordered = sorted(rows, key=lambda row: row["local"])
    episodes = 0
    current = 0
    episode_hours = 0
    for row in ordered:
        if row["dust"] >= DUST_THRESHOLD:
            episode_hours += 1
            current += 1
        elif current:
            episodes += 1
            current = 0
    if current:
        episodes += 1

    return {
        "hours": len(rows),
        "duplicate_timestamps": duplicates,
        "missing_weather": sum(1 for row in rows if not row["has_weather"]),
        "negative_values": sum(1 for row in rows if row["pm25"] < 0 or row["pm10"] < 0 or row["dust"] < 0),
        "local_days": len(daily),
        "days_off_24": sorted(str(day) for day, item in daily.items() if item["hours"] != 24),
        "pm25_mean": sum(row["pm25"] for row in rows) / len(rows),
        "pm10_mean": sum(row["pm10"] for row in rows) / len(rows),
        "hours_over_pm25_guideline": sum(1 for row in rows if row["pm25"] > PM25_GUIDELINE),
        "days_over_pm25_guideline": sum(1 for item in daily.values() if item["pm25_mean"] > PM25_GUIDELINE),
        "days_over_pm10_guideline": sum(1 for item in daily.values() if item["pm10_mean"] > PM10_GUIDELINE),
        "dust_hours": sum(1 for row in rows if row["dust"] >= DUST_THRESHOLD),
        "dust_days": sum(1 for item in daily.values() if item["dust_hours"] > 0),
        "dust_episodes": episodes,
        "dust_episode_hours": episode_hours,
        "worst_day": str(max(daily.items(), key=lambda pair: pair[1]["pm25_mean"])[0]),
    }


def warehouse_numbers(database: Path) -> dict:
    con = duckdb.connect(str(database), read_only=True)
    facts = con.execute(
        """
        select count(*), count(distinct local_date),
               avg(pm2_5_ugm3), avg(pm10_ugm3),
               count(*) filter (where pm2_5_ugm3 > 15),
               count(*) filter (where is_dust_hour)
        from analytics.fct_hourly_air_quality
        """
    ).fetchone()
    daily = con.execute(
        """
        select count(*),
               count(*) filter (where breaches_pm25_daily_guideline),
               count(*) filter (where breaches_pm10_daily_guideline),
               count(*) filter (where has_dust_hour)
        from analytics.mart_daily_air_quality
        """
    ).fetchone()
    episodes = con.execute(
        "select count(*), coalesce(sum(duration_hours), 0) from analytics.mart_dust_episodes"
    ).fetchone()
    worst = con.execute(
        "select local_date from analytics.mart_daily_air_quality order by pm2_5_mean_ugm3 desc limit 1"
    ).fetchone()[0]
    con.close()
    return {
        "hours": facts[0],
        "local_days": facts[1],
        "pm25_mean": facts[2],
        "pm10_mean": facts[3],
        "hours_over_pm25_guideline": facts[4],
        "dust_hours": facts[5],
        "days_over_pm25_guideline": daily[1],
        "days_over_pm10_guideline": daily[2],
        "dust_days": daily[3],
        "dust_episodes": episodes[0],
        "dust_episode_hours": episodes[1],
        "worst_day": str(worst),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--raw-dir", default=str(ROOT / "data/raw"))
    parser.add_argument("--database", default=str(ROOT / "data/warehouse/air_quality.duckdb"))
    parser.add_argument("--out", default=str(ROOT / "docs/validation.json"))
    args = parser.parse_args()

    raw_dir = Path(args.raw_dir)
    manifest = read_manifest(raw_dir)
    extracts = check_extracts(raw_dir, manifest)
    recomputed = recompute(raw_dir)
    warehouse = warehouse_numbers(Path(args.database))

    comparisons = []
    for key in (
        "hours",
        "local_days",
        "hours_over_pm25_guideline",
        "days_over_pm25_guideline",
        "days_over_pm10_guideline",
        "dust_hours",
        "dust_days",
        "dust_episodes",
        "dust_episode_hours",
        "worst_day",
    ):
        comparisons.append(
            {
                "metric": key,
                "recomputed_from_csv": recomputed[key],
                "dbt_mart": warehouse[key],
                "match": recomputed[key] == warehouse[key],
            }
        )
    for key, tolerance in (("pm25_mean", 0.0001), ("pm10_mean", 0.0001)):
        comparisons.append(
            {
                "metric": key,
                "recomputed_from_csv": round(recomputed[key], 6),
                "dbt_mart": round(warehouse[key], 6),
                "match": abs(recomputed[key] - warehouse[key]) <= tolerance,
            }
        )

    structural = {
        "duplicate_timestamps": recomputed["duplicate_timestamps"],
        "missing_weather": recomputed["missing_weather"],
        "negative_values": recomputed["negative_values"],
        "days_off_24": recomputed["days_off_24"],
    }
    passed = (
        extracts["passed"]
        and all(item["match"] for item in comparisons)
        and structural["duplicate_timestamps"] == 0
        and structural["missing_weather"] == 0
        and structural["negative_values"] == 0
        and len(structural["days_off_24"]) == 2
    )

    report = {
        "engine": "Python standard library (csv, gzip, zoneinfo) against the DuckDB marts",
        "window": [str(WINDOW_START), str(WINDOW_END)],
        "tables": {"air_quality_hourly": recomputed["hours"], "local_days": recomputed["local_days"]},
        "extracts": extracts,
        "structural_checks": structural,
        "comparisons": comparisons,
        "status": "pass" if passed else "fail",
    }
    Path(args.out).parent.mkdir(parents=True, exist_ok=True)
    Path(args.out).write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "structural_checks")}, indent=2))
    for item in comparisons:
        print(f"{item['metric']}: csv={item['recomputed_from_csv']} dbt={item['dbt_mart']} match={item['match']}")
    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())
