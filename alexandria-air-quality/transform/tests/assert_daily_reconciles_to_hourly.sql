-- The daily mart must be the hourly fact re-aggregated: same hours, same means.
with daily as (

    select * from {{ ref('mart_daily_air_quality') }}

),

hourly as (

    select
        local_date,
        count(*) as hours_observed,
        avg(pm2_5_ugm3) as pm2_5_mean_ugm3,
        avg(pm10_ugm3) as pm10_mean_ugm3,
        count(*) filter (where is_dust_hour) as dust_hours
    from {{ ref('fct_hourly_air_quality') }}
    group by local_date

)

select
    daily.local_date,
    daily.hours_observed as daily_hours,
    hourly.hours_observed as hourly_hours,
    daily.pm2_5_mean_ugm3 as daily_pm25,
    hourly.pm2_5_mean_ugm3 as hourly_pm25
from daily
join hourly using (local_date)
where daily.hours_observed <> hourly.hours_observed
   or abs(daily.pm2_5_mean_ugm3 - hourly.pm2_5_mean_ugm3) > 0.000001
   or abs(daily.pm10_mean_ugm3 - hourly.pm10_mean_ugm3) > 0.000001
   or daily.dust_hours <> hourly.dust_hours
