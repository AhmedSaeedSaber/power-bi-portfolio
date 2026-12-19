#!/usr/bin/env python3
"""Extract hourly air-quality and weather observations for Alexandria from Open-Meteo.

Writes one gzipped JSON extract per dataset into data/raw/ and records the request,
row count and checksum in data/raw/manifest.json. The extract files are the snapshot
the rest of the pipeline reads, so a clone builds without calling the API.
"""
from __future__ import annotations

import argparse
import gzip
import hashlib
import json
import sys
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

LATITUDE = 31.2001
LONGITUDE = 29.9187
TIMEZONE = "UTC"

SOURCES = {
    "air_quality": {
        "endpoint": "https://air-quality-api.open-meteo.com/v1/air-quality",
        "variables": [
            "pm2_5",
            "pm10",
            "nitrogen_dioxide",
            "ozone",
            "sulphur_dioxide",
            "carbon_monoxide",
            "european_aqi",
            "us_aqi",
            "dust",
        ],
        "attribution": (
            "Air-quality data by Open-Meteo.com (CAMS European and global, Copernicus), CC BY 4.0"
        ),
    },
    "weather": {
        "endpoint": "https://archive-api.open-meteo.com/v1/archive",
        "variables": [
            "temperature_2m",
            "relative_humidity_2m",
            "precipitation",
            "wind_speed_10m",
            "wind_direction_10m",
        ],
        "attribution": (
            "Weather data by Open-Meteo.com (ERA5 reanalysis, Copernicus C3S/ECMWF), CC BY 4.0"
        ),
    },
}


def build_url(endpoint: str, variables: list[str], start: str, end: str) -> str:
    params = {
        "latitude": f"{LATITUDE}",
        "longitude": f"{LONGITUDE}",
        "start_date": start,
        "end_date": end,
        "hourly": ",".join(variables),
        "timezone": TIMEZONE,
    }
    query = "&".join(f"{key}={value}" for key, value in params.items())
    return f"{endpoint}?{query}"


def fetch(url: str, attempts: int = 3, pause: float = 2.0) -> tuple[bytes, int]:
    last_error: Exception | None = None
    for attempt in range(1, attempts + 1):
        try:
            with urllib.request.urlopen(url, timeout=60) as response:
                return response.read(), response.status
        except (urllib.error.URLError, TimeoutError) as error:  # network hiccups
            last_error = error
            if attempt < attempts:
                time.sleep(pause * attempt)
    raise RuntimeError(f"extract failed after {attempts} attempts: {last_error}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", default="2025-12-01", help="first day, YYYY-MM-DD")
    parser.add_argument("--end", default="2026-11-30", help="last day, YYYY-MM-DD")
    parser.add_argument("--out-dir", default="data/raw")
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    manifest_path = out_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text()) if manifest_path.exists() else {"extracts": []}
    manifest["latitude"] = LATITUDE
    manifest["longitude"] = LONGITUDE
    manifest["timezone"] = TIMEZONE

    for name, source in SOURCES.items():
        url = build_url(source["endpoint"], source["variables"], args.start, args.end)
        payload, status = fetch(url)
        body = json.loads(payload)
        hourly = body.get("hourly") or {}
        stamps = hourly.get("time") or []
        if not stamps:
            raise RuntimeError(f"{name}: response contained no hourly rows")
        for variable in source["variables"]:
            if variable not in hourly:
                raise RuntimeError(f"{name}: variable {variable} missing from the response")

        target = out_dir / f"{name}_{args.start}_{args.end}.json.gz"
        with gzip.open(target, "wb", compresslevel=9) as handle:
            handle.write(payload)
        entry = {
            "dataset": name,
            "file": target.name,
            "request_url": url,
            "fetched_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "http_status": status,
            "rows": len(stamps),
            "first_observation_utc": stamps[0],
            "last_observation_utc": stamps[-1],
            "sha256": hashlib.sha256(payload).hexdigest(),
            "response_latitude": body.get("latitude"),
            "response_longitude": body.get("longitude"),
            "response_elevation_m": body.get("elevation"),
            "attribution": source["attribution"],
        }
        manifest["extracts"] = [
            item
            for item in manifest["extracts"]
            if not (item["dataset"] == name and item["file"] == target.name)
        ]
        manifest["extracts"].append(entry)
        print(f"{name}: {len(stamps)} hourly rows -> {target}")

    manifest["extracts"] = [
        item for item in manifest["extracts"] if (out_dir / item["file"]).exists()
    ]
    manifest["extracts"].sort(key=lambda item: (item["dataset"], item["first_observation_utc"]))
    manifest_path.write_text(json.dumps(manifest, indent=2) + "\n")
    print(f"manifest: {manifest_path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
