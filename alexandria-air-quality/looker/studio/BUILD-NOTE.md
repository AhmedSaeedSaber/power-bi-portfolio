# Looker Studio build note

The data is already in a Google Sheet, so this is a click-through job rather than a data job.

Sheet: https://docs.google.com/spreadsheets/d/1LVjui8EeEGsdFpMprjerjtdBZZ1JMUqGmfO4wLH8oQQ/edit

Four tabs, one per mart: `daily` (365 rows), `hour_of_day` (24), `monthly` (12), `dust_episodes` (41). The
hourly fact is not in the sheet because 8,760 rows are awkward to edit by hand; the CSV is in `csv/` if you
want it as a fifth tab, or connect Studio straight to it after uploading.

I got as far as the sheet. When I opened Looker Studio it asked me to authorise the Data Studio API for the
account and put a reCAPTCHA in front of it, and I am not going to click through an account authorisation and
a captcha on your behalf. So the report itself is not built. The steps below are what is left.

## Build it

1. Open lookerstudio.google.com and click **Create**, then **Report**. Authorise when it asks; that prompt is
   the one I stopped at.
2. **Add data**, choose **Google Sheets**, pick the sheet above, and add the `daily` tab.
3. On the first page, add:
   - a **scorecard** with `pm2_5_mean_ugm3` aggregated as Average, titled "Annual mean PM2.5". It should read
     15.65.
   - a **scorecard** with `breaches_pm25_daily_guideline` as a Count of true, titled "Days over the guideline".
     120.
   - a **time series** with `local_date` as the dimension and `pm2_5_mean_ugm3` as the metric.
   - a **bar chart** with `dust_class` as the dimension and `pm2_5_mean_ugm3` averaged as the metric.
4. Second page, **Add data** again and pick the `hour_of_day` tab: a line chart with `local_hour` as the
   dimension and `pm2_5_mean_ugm3` and `nitrogen_dioxide_mean_ugm3` as two metrics. That is the morning peak
   at 08:00.
5. Third page, add the `monthly` tab: a column chart of `month` against `pm2_5_mean_ugm3`, and a table with
   `month`, `days_over_pm25_guideline`, `dust_hours`.
6. **Share**, then **Manage access**, and set it to anyone with the link can view. Do the same on the sheet,
   or viewers will hit a permission wall on the data source.

## The numbers it should reproduce

| What | Where | Value |
|---|---|---|
| Annual mean PM2.5 | daily | 15.65 µg/m³ |
| Days over the 24-hour guideline | daily | 120 of 365 |
| Days with modelled dust | daily | 45 |
| Dust hours | daily, summed | 561 |
| Dust episodes | dust_episodes, count | 41 |
| Longest episode | dust_episodes | 60 hours from 31 January 2026 |
| Worst day | daily | 78.1 µg/m³ on 7 January 2026 |
| Morning peak | hour_of_day | 17.2 µg/m³ at 08:00, against 13.6 at 17:00 |

If a scorecard disagrees with that table, the aggregation is wrong, not the data.

The CSVs in `csv/` are the same tables, exported by `export_for_studio.py`. Regenerate them after a pipeline
run and the sheet can be refreshed the same way.
