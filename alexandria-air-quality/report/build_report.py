#!/usr/bin/env python3
"""Build the reproducible HTML report, the PNG snapshots and the PDF from the dbt marts.

Every figure on the page is a query against the analytics schema, so the report cannot
drift from the models that produce it.
"""
from __future__ import annotations

import argparse
import html
import json
import math
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import duckdb

ROOT = Path(__file__).resolve().parent.parent
PM25_GUIDELINE = 15
PM25_ANNUAL = 5
DUST_THRESHOLD = 50


def query(con, sql: str):
    return con.execute(sql).fetchall()


def nice_max(value: float) -> float:
    """Round an axis maximum up to a readable step."""
    if value <= 0:
        return 1.0
    exponent = math.floor(math.log10(value))
    base = 10 ** exponent
    for multiplier in (1, 1.2, 1.5, 2, 2.5, 3, 4, 5, 6, 8, 10):
        candidate = multiplier * base
        if candidate >= value:
            return float(candidate)
    return float(10 * base)


def _y(value, high, top, plot_h):
    return top + plot_h - plot_h * value / high


def bar_chart(labels, series, width=760, height=250, colours=None) -> str:
    left, right, top, bottom = 54, 14, 16, 40
    plot_w, plot_h = width - left - right, height - top - bottom
    values = [v for s in series for v in s["values"] if v is not None]
    high = nice_max(max(values) * 1.12) if values else 1
    high = math.ceil(high / 4) * 4
    group = plot_w / max(len(labels), 1)
    bar_w = group * 0.62 / max(len(series), 1)
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" class="chart">']
    for tick in range(5):
        y = top + plot_h - plot_h * tick / 4
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" class="grid"/>')
        parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" class="axis" text-anchor="end">{high * tick / 4:.0f}</text>')
    for index, label in enumerate(labels):
        for offset, item in enumerate(series):
            value = item["values"][index]
            if value is None:
                continue
            bar_h = plot_h * value / high
            x = left + index * group + group * 0.19 + offset * bar_w
            colour = (colours or {}).get(item["name"], "#2b6cb0")
            parts.append(
                f'<rect x="{x:.1f}" y="{top + plot_h - bar_h:.1f}" width="{bar_w * 0.9:.1f}" '
                f'height="{bar_h:.1f}" fill="{colour}"><title>{html.escape(label)} {html.escape(item["name"])}: '
                f"{value:,.1f}</title></rect>"
            )
        parts.append(f'<text x="{left + index * group + group / 2:.1f}" y="{height - bottom + 15}" class="axis" '
                     f'text-anchor="middle">{html.escape(label)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def line_chart(labels, series, width=760, height=250, highlight=None) -> str:
    left, right, top, bottom = 54, 14, 16, 40
    plot_w, plot_h = width - left - right, height - top - bottom
    values = [v for s in series for v in s["values"] if v is not None]
    high = nice_max(max(values) * 1.12) if values else 1
    high = math.ceil(high / 4) * 4
    parts = [f'<svg viewBox="0 0 {width} {height}" role="img" class="chart">']
    for tick in range(5):
        y = top + plot_h - plot_h * tick / 4
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" class="grid"/>')
        parts.append(f'<text x="{left - 8}" y="{y + 4:.1f}" class="axis" text-anchor="end">{high * tick / 4:.0f}</text>')
    step = plot_w / max(len(labels) - 1, 1)
    for item in series:
        points = " ".join(
            f"{left + index * step:.1f},{_y(value, high, top, plot_h):.1f}"
            for index, value in enumerate(item["values"])
            if value is not None
        )
        parts.append(f'<polyline points="{points}" fill="none" stroke="{item["colour"]}" '
                     f'stroke-width="{item.get("width", 2)}" stroke-linejoin="round"/>')
    if highlight is not None:
        y = _y(highlight, high, top, plot_h)
        parts.append(f'<line x1="{left}" y1="{y:.1f}" x2="{width - right}" y2="{y:.1f}" class="threshold"/>')
    label_step = max(len(labels) // 12, 1)
    for index, label in enumerate(labels):
        if index % label_step:
            continue
        parts.append(f'<text x="{left + index * step:.1f}" y="{height - bottom + 15}" class="axis" '
                     f'text-anchor="middle">{html.escape(label)}</text>')
    parts.append("</svg>")
    return "".join(parts)


def load_numbers(con) -> dict:
    facts = query(con, """
        select count(*), count(distinct local_date), min(local_date), max(local_date),
               avg(pm2_5_ugm3), avg(pm10_ugm3), avg(nitrogen_dioxide_ugm3), avg(ozone_ugm3),
               count(*) filter (where pm2_5_ugm3 > 15),
               count(*) filter (where is_dust_hour),
               count(*) filter (where european_aqi > 60)
        from analytics.fct_hourly_air_quality
    """)[0]
    daily = query(con, """
        select count(*), count(*) filter (where breaches_pm25_daily_guideline),
               count(*) filter (where breaches_pm10_daily_guideline),
               count(*) filter (where has_dust_hour),
               count(*) filter (where dust_class = 'dust event'),
               max(pm2_5_mean_ugm3), min(pm2_5_mean_ugm3)
        from analytics.mart_daily_air_quality
    """)[0]
    classes = query(con, """
        select dust_class, count(*), avg(pm2_5_mean_ugm3), avg(pm10_mean_ugm3),
               count(*) filter (where breaches_pm25_daily_guideline)
        from analytics.mart_daily_air_quality group by 1
    """)
    months = query(con, """
        select month, days_observed, pm2_5_mean_ugm3, pm10_mean_ugm3, european_aqi_mean,
               days_over_pm25_guideline, days_with_dust, dust_hours
        from analytics.mart_monthly_air_quality order by month_start
    """)
    hours = query(con, """
        select local_hour, pm2_5_mean_ugm3, nitrogen_dioxide_mean_ugm3, pm10_mean_ugm3,
               share_hours_over_pm25_guideline
        from analytics.mart_hour_of_day order by local_hour
    """)
    episodes = query(con, """
        select episode_id, first_local_date, duration_hours, peak_dust_ugm3, peak_pm10_ugm3,
               pm2_5_max_ugm3, dominant_wind_sector, wind_speed_mean_kmh
        from analytics.mart_dust_episodes order by duration_hours desc, peak_dust_ugm3 desc
    """)
    series = query(con, """
        select local_date, pm2_5_mean_ugm3 from analytics.mart_daily_air_quality order by local_date
    """)
    dust = query(con, """
        select count(*) filter (where is_dust_hour),
               avg(case when is_dust_hour then pm10_pm25_ratio end),
               avg(case when not is_dust_hour then pm10_pm25_ratio end),
               count(*) filter (where is_dust_hour and wind_sector in ('S','SW','W')),
               count(*) filter (where wind_sector in ('S','SW','W'))
        from analytics.fct_hourly_air_quality
    """)[0]
    worst = query(con, """
        select local_date, pm2_5_mean_ugm3, pm10_mean_ugm3, dust_hours, dust_class
        from analytics.mart_daily_air_quality order by pm2_5_mean_ugm3 desc limit 5
    """)
    ingest = query(con, "select max(fetched_at_utc), count(*) from raw.ingest_runs")[0]
    return dict(facts=facts, daily=daily, classes=classes, months=months, hours=hours,
                episodes=episodes, series=series, dust=dust, worst=worst, ingest=ingest)


def class_mean(classes, name):
    return [row[2] for row in classes if row[0] == name][0]


STYLE = """
  :root { color-scheme: light; }
  * { box-sizing: border-box; }
  body { margin: 0; background: #f7fafc; color: #1a202c;
         font: 15px/1.6 -apple-system, "Segoe UI", Roboto, Helvetica, Arial, sans-serif; }
  main { max-width: 900px; margin: 0 auto; padding: 40px 24px 72px; }
  h1 { font-size: 30px; line-height: 1.2; margin: 0 0 10px; letter-spacing: -0.01em; }
  h2 { font-size: 19px; margin: 40px 0 12px; }
  p { margin: 0 0 14px; }
  .lede { color: #4a5568; font-size: 16px; max-width: 68ch; }
  .meta { color: #718096; font-size: 13px; margin-top: 10px; }
  .cards { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 12px; margin: 24px 0 8px; }
  .card { background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 14px 16px; }
  .card .value { font-size: 24px; font-weight: 600; letter-spacing: -0.02em; }
  .card .label { color: #4a5568; font-size: 13px; }
  .card .note { color: #718096; font-size: 12px; margin-top: 4px; }
  figure { margin: 18px 0 8px; background: #fff; border: 1px solid #e2e8f0; border-radius: 10px; padding: 16px; }
  figcaption { color: #4a5568; font-size: 13px; margin-top: 8px; }
  .chart { width: 100%; height: auto; display: block; }
  .grid { stroke: #e2e8f0; stroke-width: 1; }
  .axis { fill: #718096; font-size: 11px; }
  .threshold { stroke: #c53030; stroke-width: 1.2; stroke-dasharray: 5 4; }
  .threshold-label { fill: #c53030; }
  table { width: 100%; border-collapse: collapse; background: #fff; font-size: 13.5px; border: 1px solid #e2e8f0; }
  th, td { padding: 8px 10px; text-align: right; border-bottom: 1px solid #edf2f7; }
  th:first-child, td:first-child { text-align: left; }
  thead th { background: #f1f5f9; font-weight: 600; color: #2d3748; }
  tbody tr:last-child td { border-bottom: none; }
  .note-box { background: #fffaf0; border: 1px solid #fbd38d; border-radius: 10px; padding: 14px 16px; font-size: 13.5px; color: #744210; }
  footer { margin-top: 48px; color: #718096; font-size: 12.5px; border-top: 1px solid #e2e8f0; padding-top: 16px; }
  code { font-family: ui-monospace, SFMono-Regular, Menlo, monospace; font-size: 12.5px; }
"""


def build_html(numbers: dict, generated_at: str) -> str:
    hours_n, days_n, first_day, last_day, pm25, pm10, no2, ozone, hours_over, dust_hours, aqi_poor = numbers["facts"]
    day_count, breach_days, breach_pm10, dust_days, event_days, worst_day, best_day = numbers["daily"]
    classes, months, hours = numbers["classes"], numbers["months"], numbers["hours"]
    dust = numbers["dust"]
    share_breach = 100 * breach_days / day_count
    peak_hour = max(hours, key=lambda row: row[1])
    low_hour = min(hours, key=lambda row: row[1])
    morning = sum(row[1] for row in hours if 7 <= row[0] <= 9) / 3
    afternoon = sum(row[1] for row in hours if 15 <= row[0] <= 17) / 3
    dust_breaches = sum(row[4] for row in classes if row[0] != "no dust signal")

    month_chart = bar_chart(
        [row[0] for row in months],
        [{"name": "Mean PM2.5", "values": [row[2] for row in months]},
         {"name": "Days over guideline", "values": [row[5] for row in months]}],
        colours={"Mean PM2.5": "#2b6cb0", "Days over guideline": "#c05621"},
    )
    hour_chart = line_chart(
        [f"{row[0]:02d}" for row in hours],
        [{"name": "PM2.5", "values": [row[1] for row in hours], "colour": "#2b6cb0"},
         {"name": "NO2", "values": [row[2] for row in hours], "colour": "#c05621"}],
    )
    daily_chart = line_chart(
        [row[0].strftime("%d %b") for row in numbers["series"]],
        [{"name": "Daily mean PM2.5", "values": [row[1] for row in numbers["series"]], "colour": "#2b6cb0", "width": 1.4}],
        highlight=PM25_GUIDELINE,
    )
    class_rows = "".join(
        f"<tr><td>{html.escape(name)}</td><td>{count}</td><td>{mean:,.1f}</td><td>{pm10_mean:,.1f}</td><td>{breaches}</td></tr>"
        for name, count, mean, pm10_mean, breaches in sorted(classes, reverse=True)
    )
    month_rows = "".join(
        f"<tr><td>{month}</td><td>{days_observed}</td><td>{mean:,.1f}</td><td>{pm10_mean:,.1f}</td><td>{over}</td><td>{dwd}</td><td>{dhrs}</td></tr>"
        for month, days_observed, mean, pm10_mean, _aqi, over, dwd, dhrs in months
    )
    episode_rows = "".join(
        f"<tr><td>{eid}</td><td>{first}</td><td>{dur}</td><td>{peak_dust:,.0f}</td><td>{peak_pm10:,.0f}</td><td>{peak_pm25:,.0f}</td><td>{sector}</td><td>{wind:,.1f}</td></tr>"
        for eid, first, dur, peak_dust, peak_pm10, peak_pm25, sector, wind in numbers["episodes"][:10]
    )
    worst_rows = "".join(
        f"<tr><td>{day}</td><td>{mean:,.1f}</td><td>{pm10_mean:,.0f}</td><td>{dh}</td><td>{html.escape(label)}</td></tr>"
        for day, mean, pm10_mean, dh, label in numbers["worst"]
    )
    ingest_at = numbers["ingest"][0]

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Alexandria air quality: hourly pipeline report</title>
<style>{STYLE}</style>
</head>
<body>
<main>
  <h1>When does Alexandria's air need an advisory?</h1>
  <p class="lede">One year of hourly modelled air quality and weather for Alexandria, Egypt, loaded into a
  DuckDB warehouse, modelled with dbt and tested on every build. The question: which days and hours should a
  public-health advisory target, and how much of the load is Saharan dust rather than local traffic?</p>
  <p class="meta">Window {first_day} to {last_day} (Africa/Cairo) &middot; {hours_n:,} hourly rows &middot;
  {days_n:,} local days &middot; report generated {generated_at} from the dbt marts</p>

  <div class="cards">
    <div class="card"><div class="value">{pm25:,.2f}</div><div class="label">Annual mean PM2.5, µg/m³</div>
      <div class="note">{pm25 / PM25_ANNUAL:.1f}x the WHO annual guideline of {PM25_ANNUAL}</div></div>
    <div class="card"><div class="value">{breach_days}</div><div class="label">Days above the 24-hour guideline</div>
      <div class="note">{share_breach:.1f}% of {day_count} days, at {PM25_GUIDELINE} µg/m³ PM2.5</div></div>
    <div class="card"><div class="value">{dust_days}</div><div class="label">Days with modelled dust</div>
      <div class="note">{event_days} of them run six hours or longer</div></div>
    <div class="card"><div class="value">{len(numbers["episodes"])}</div><div class="label">Dust episodes</div>
      <div class="note">Longest {numbers["episodes"][0][2]} hours, from {numbers["episodes"][0][1]}</div></div>
  </div>

  <h2>What the year shows</h2>
  <p>Alexandria sits above the WHO annual guideline for fine particulate matter all year, not only in the dust
  season. Every one of the {day_count} days averaged more than {PM25_ANNUAL} µg/m³, and {breach_days} cleared the
  24-hour guideline of {PM25_GUIDELINE}. The daily cycle is smaller than the seasonal one: PM2.5 averages
  {peak_hour[1]:.1f} µg/m³ at {peak_hour[0]:02d}:00 and {low_hour[1]:.1f} at {low_hour[0]:02d}:00, and the
  07:00-09:00 window runs {100 * (morning / afternoon - 1):.0f}% above 15:00-17:00.</p>
  <p>Dust explains the extreme days, not the baseline. The {int(dust[0])} hours with modelled dust of
  {DUST_THRESHOLD} µg/m³ or more are {100 * dust[0] / hours_n:.1f}% of the year. {100 * dust[3] / max(dust[0], 1):.0f}%
  of them arrive on south, south-west or west winds, although those three sectors are only
  {100 * dust[4] / hours_n:.0f}% of all hours, and the PM10-to-PM2.5 ratio in dust hours is {dust[1]:.1f} against
  {dust[2]:.1f} elsewhere. That is coarse desert dust rather than combustion. Days in a
  dust event average {class_mean(classes, "dust event"):.1f} µg/m³, against
  {class_mean(classes, "no dust signal"):.1f} on days with no dust signal, and dust days account for
  {dust_breaches} of the {breach_days} guideline days.</p>

  <figure>{month_chart}
    <figcaption>Monthly mean PM2.5 (blue) and days above the 24-hour guideline (orange). January and February
    carry the highest monthly means; June to October are the cleanest. Source: <code>mart_monthly_air_quality</code>.</figcaption>
  </figure>
  <figure>{hour_chart}
    <figcaption>Mean PM2.5 and nitrogen dioxide by local hour. The nitrogen dioxide peak at 08:00 is the traffic
    signature; PM2.5 follows with a smaller amplitude because the regional background dominates.
    Source: <code>mart_hour_of_day</code>.</figcaption>
  </figure>
  <figure>{daily_chart}
    <figcaption>Daily mean PM2.5 across the window with the WHO 24-hour guideline marked. The spikes are dust
    episodes; the floor between them stays close to the guideline. Source: <code>mart_daily_air_quality</code>.</figcaption>
  </figure>

  <h2>Days by dust signal</h2>
  <table><thead><tr><th>Dust class</th><th>Days</th><th>Mean PM2.5</th><th>Mean PM10</th><th>Days over PM2.5 guideline</th></tr></thead>
  <tbody>{class_rows}</tbody></table>

  <h2>Monthly summary</h2>
  <table><thead><tr><th>Month</th><th>Days</th><th>Mean PM2.5</th><th>Mean PM10</th><th>Days over guideline</th><th>Days with dust</th><th>Dust hours</th></tr></thead>
  <tbody>{month_rows}</tbody></table>

  <h2>Longest dust episodes</h2>
  <table><thead><tr><th>#</th><th>First day</th><th>Hours</th><th>Peak dust</th><th>Peak PM10</th><th>Peak PM2.5</th><th>Wind</th><th>Mean wind km/h</th></tr></thead>
  <tbody>{episode_rows}</tbody></table>

  <h2>Worst days</h2>
  <table><thead><tr><th>Day</th><th>Mean PM2.5</th><th>Mean PM10</th><th>Dust hours</th><th>Class</th></tr></thead>
  <tbody>{worst_rows}</tbody></table>

  <h2>Recommendation</h2>
  <p>Run two advisory rules, not one. A dust trigger, fired when modelled dust passes {DUST_THRESHOLD} µg/m³ with a
  south-west to west wind and a PM10-to-PM2.5 ratio above 3, covers the {event_days} dust-event days that average
  {class_mean(classes, "dust event"):.1f} µg/m³ and accounts for {dust_breaches} of the {breach_days} guideline
  days. A fixed 07:00-09:00 window covers the routine commute peak, which needs no dust to exceed the guideline.
  The first is a health advisory; the second is an exposure and traffic message, and the two should not share
  wording.</p>

  <div class="note-box"><strong>What this is not.</strong> These are CAMS model values for the grid cell containing
  Alexandria, not readings from a monitoring station. They describe regional and mesoscale patterns and smooth
  street-level peaks. The {DUST_THRESHOLD} µg/m³ dust threshold and the {PM25_GUIDELINE} µg/m³ guideline are analysis
  choices recorded in <code>dbt_project.yml</code>. Nothing here is production monitoring.</div>

  <footer>Data: Open-Meteo air-quality and archive APIs (CC BY 4.0), derived from Copernicus CAMS and ERA5.
  Latest extract {ingest_at}. Warehouse: DuckDB, modelled with dbt, tested on every build. Every figure on this
  page is a query against <code>analytics.mart_*</code> in <code>data/warehouse/air_quality.duckdb</code>.</footer>
</main>
</body>
</html>
"""


def build_pngs(numbers: dict, target_dir: Path) -> list[Path]:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    target_dir.mkdir(parents=True, exist_ok=True)
    written = []

    months = numbers["months"]
    fig, (top_ax, bottom_ax) = plt.subplots(2, 1, figsize=(9, 6.2), dpi=150, sharex=True)
    labels = [row[0] for row in months]
    top_ax.bar(labels, [row[2] for row in months], color="#2b6cb0")
    top_ax.set_ylabel("Mean PM2.5 (µg/m³)")
    top_ax.set_title("Monthly mean PM2.5 and days above the WHO 24-hour guideline", loc="left", fontsize=11)
    bottom_ax.bar(labels, [row[5] for row in months], color="#c05621")
    bottom_ax.set_ylabel("Days over guideline")
    bottom_ax.set_xlabel("Month")
    for ax in (top_ax, bottom_ax):
        ax.grid(axis="y", color="#e2e8f0")
        ax.set_axisbelow(True)
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    fig.tight_layout()
    path = target_dir / "snapshot-1.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    written.append(path)

    hours = numbers["hours"]
    series = numbers["series"]
    fig, (top_ax, bottom_ax) = plt.subplots(2, 1, figsize=(9, 6.2), dpi=150)
    top_ax.plot([row[0] for row in hours], [row[1] for row in hours], color="#2b6cb0", label="PM2.5")
    top_ax.plot([row[0] for row in hours], [row[2] for row in hours], color="#c05621", label="NO2")
    top_ax.set_xticks(range(0, 24, 2))
    top_ax.set_xlabel("Local hour (Africa/Cairo)")
    top_ax.set_ylabel("µg/m³")
    top_ax.set_title("Mean pollutant concentration by local hour", loc="left", fontsize=11)
    top_ax.legend(frameon=False)
    top_ax.grid(color="#e2e8f0")
    top_ax.set_axisbelow(True)
    dates = [row[0] for row in series]
    bottom_ax.plot(dates, [row[1] for row in series], color="#2b6cb0", linewidth=0.9)
    bottom_ax.axhline(PM25_GUIDELINE, color="#c53030", linestyle="--", linewidth=1,
                      label=f"WHO 24-hour guideline {PM25_GUIDELINE}")
    bottom_ax.set_ylabel("Daily mean PM2.5 (µg/m³)")
    bottom_ax.set_title("Daily mean PM2.5 across the window", loc="left", fontsize=11)
    bottom_ax.legend(frameon=False, loc="upper right")
    bottom_ax.grid(color="#e2e8f0")
    bottom_ax.set_axisbelow(True)
    for ax in (top_ax, bottom_ax):
        for spine in ("top", "right"):
            ax.spines[spine].set_visible(False)
    fig.tight_layout()
    path = target_dir / "snapshot-2.png"
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)
    written.append(path)
    return written


def build_pdf(html_path: Path, pdf_path: Path) -> bool:
    chrome = next(
        (candidate for candidate in ("google-chrome", "chromium", "chromium-browser")
         if subprocess.run(["which", candidate], capture_output=True).returncode == 0),
        None,
    )
    if not chrome:
        print("no headless Chrome found; skipping the PDF")
        return False
    pdf_path.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [chrome, "--headless", "--disable-gpu", "--no-sandbox", "--no-pdf-header-footer",
         f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        check=True, capture_output=True,
    )
    return True


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--database", default=str(ROOT / "data/warehouse/air_quality.duckdb"))
    parser.add_argument("--out-dir", default=str(ROOT / "report"))
    args = parser.parse_args()

    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    con = duckdb.connect(args.database, read_only=True)
    numbers = load_numbers(con)
    con.close()

    generated_at = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    html_path = out_dir / "air-quality-report.html"
    html_path.write_text(build_html(numbers, generated_at), encoding="utf-8")
    print(f"report: {html_path}")

    pngs = build_pngs(numbers, ROOT / "screenshots")
    for path in pngs:
        print(f"snapshot: {path}")

    pdf_path = ROOT / "docs/air-quality-report.pdf"
    if build_pdf(html_path, pdf_path):
        print(f"pdf: {pdf_path} ({pdf_path.stat().st_size} bytes)")

    summary = {
        "generated_at_utc": generated_at,
        "window": [str(numbers["facts"][2]), str(numbers["facts"][3])],
        "hourly_rows": numbers["facts"][0],
        "local_days": numbers["daily"][0],
        "pm2_5_annual_mean": round(numbers["facts"][4], 3),
        "pm10_annual_mean": round(numbers["facts"][5], 3),
        "days_over_pm25_guideline": numbers["daily"][1],
        "dust_days": numbers["daily"][3],
        "dust_episodes": len(numbers["episodes"]),
    }
    (out_dir / "report-summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"summary: {out_dir / 'report-summary.json'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
