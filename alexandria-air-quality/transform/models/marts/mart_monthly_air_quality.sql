with daily as (

    select * from {{ ref('mart_daily_air_quality') }}

)

select
    date_trunc('month', local_date) as month_start,
    strftime(date_trunc('month', local_date), '%Y-%m') as month,
    count(*) as days_observed,
    avg(pm2_5_mean_ugm3) as pm2_5_mean_ugm3,
    max(pm2_5_mean_ugm3) as pm2_5_worst_day_mean_ugm3,
    avg(pm10_mean_ugm3) as pm10_mean_ugm3,
    avg(european_aqi_mean) as european_aqi_mean,
    max(european_aqi_max) as european_aqi_max,
    count(*) filter (where breaches_pm25_daily_guideline) as days_over_pm25_guideline,
    count(*) filter (where has_dust_hour) as days_with_dust,
    sum(dust_hours) as dust_hours
from daily
group by 1, 2
